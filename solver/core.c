/*
 * core.c - simulated annealing for simple and homophonic substitution ciphers, with optional nulls.
 *
 * The plaintext is scored with a character n-gram model (conditional log-probabilities, order N,
 * alphabet size A, stored densely as A^N floats) plus a penalty on the divergence between the
 * plaintext letter frequencies and the language's letter frequencies. The penalty keeps homophonic
 * solutions from collapsing onto a few frequent letters.
 *
 *   F(key) = W0 * mean_window_logp  -  beta * W0 * KL(p_plain || q_lang)  -  gamma * null_tokens
 *
 * W0 is the number of scorable windows when no symbol is a null, so without nulls F reduces to the
 * plain sum of window log-probabilities. A symbol may be assigned "null" (value A): its tokens are
 * dropped from the plaintext, and gamma is the price per dropped token. gamma < 0 disables nulls.
 *
 * Ciphertext tokens are integers 0..K-1; -1 marks a break (no n-gram spans it). Scoring is
 * incremental for ordinary moves; a null move rebuilds the compacted plaintext and rescores it.
 *
 * Method after Lasry (2018, PhD thesis "A Methodology for the Cryptanalysis of Classical Ciphers
 * with Search Metaheuristics") and Kopal (HistoCrypt 2019, simulated annealing for homophonic
 * substitution); this is an independent implementation.
 *
 * Build: cc -O3 -shared -fPIC -o libcore.so core.c -lm
 */
#include <math.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

static inline uint64_t rnext(uint64_t *s) {
    uint64_t x = *s;
    x ^= x << 13; x ^= x >> 7; x ^= x << 17;
    *s = x;
    return x;
}
static inline double runif(uint64_t *s) { return (rnext(s) >> 11) * (1.0 / 9007199254740992.0); }
static inline int rint_(uint64_t *s, int n) { return (int)(rnext(s) % (uint64_t)n); }

/* optional trace for visualisation: snapshots of the current key every trace_every iterations */
static int32_t *trace_buf = 0;
static int trace_cap = 0, trace_len = 0;
static long trace_every = 0;
void set_trace(int32_t *buf, int cap, long every) { trace_buf = buf; trace_cap = cap; trace_every = every; trace_len = 0; }
int get_trace_len(void) { return trace_len; }

typedef struct {
    int n, K, A, N, M, W, cn, nnull;
    const int32_t *ct;
    const float *lm;
    const double *logq;
    int32_t *cpl;      /* compacted plaintext (nulls removed), -1 at breaks */
    int *cidx;         /* original position -> compacted index, -1 for null tokens and breaks */
    int *pstart, *pos; /* CSR list of positions per symbol */
    int *lc;           /* letter counts (non-null) */
    int *stamp, stampv, *win, nwin;
} ctx;

static inline double wscore(const ctx *c, int e) {
    int64_t idx = 0;
    for (int k = e - c->N + 1; k <= e; k++) idx = idx * c->A + c->cpl[k];
    return c->lm[idx];
}

static inline int wvalid(const ctx *c, int e) {
    if (e - c->N + 1 < 0 || e >= c->cn) return 0;
    for (int k = e - c->N + 1; k <= e; k++) if (c->cpl[k] < 0) return 0;
    return 1;
}

static double kl(const ctx *c) {
    double s = 0;
    if (c->M <= 0) return 0;
    for (int l = 0; l < c->A; l++) {
        if (c->lc[l] > 0) {
            double p = (double)c->lc[l] / c->M;
            s += p * (log(p) - c->logq[l]);
        }
    }
    return s;
}

/* rebuild the compacted plaintext from the key; returns the n-gram sum */
static double rebuild(ctx *c, const int *key) {
    int j = 0;
    memset(c->lc, 0, sizeof(int) * c->A);
    c->M = 0; c->nnull = 0;
    for (int i = 0; i < c->n; i++) {
        int s = c->ct[i];
        if (s < 0) { c->cidx[i] = -1; c->cpl[j++] = -1; continue; }
        int v = key[s];
        if (v >= c->A) { c->cidx[i] = -1; c->nnull++; continue; }
        c->cidx[i] = j; c->cpl[j++] = v; c->lc[v]++; c->M++;
    }
    c->cn = j;
    double S = 0; int W = 0;
    for (int e = c->N - 1; e < c->cn; e++) if (wvalid(c, e)) { S += wscore(c, e); W++; }
    c->W = W;
    return S;
}

static void collect(ctx *c, int s) {
    for (int j = c->pstart[s]; j < c->pstart[s + 1]; j++) {
        int q = c->cidx[c->pos[j]];
        if (q < 0) continue;
        int hi = q + c->N - 1; if (hi > c->cn - 1) hi = c->cn - 1;
        for (int e = q; e <= hi; e++) {
            if (c->stamp[e] != c->stampv && wvalid(c, e)) {
                c->stamp[e] = c->stampv;
                c->win[c->nwin++] = e;
            }
        }
    }
}

static double sumwin(const ctx *c) {
    double s = 0;
    for (int i = 0; i < c->nwin; i++) s += wscore(c, c->win[i]);
    return s;
}

/* change a non-null symbol to another letter (both old and new must be letters) */
static void setsym(ctx *c, int s, int letter, int *key) {
    int old = key[s];
    int m = c->pstart[s + 1] - c->pstart[s];
    c->lc[old] -= m;
    c->lc[letter] += m;
    key[s] = letter;
    for (int j = c->pstart[s]; j < c->pstart[s + 1]; j++) c->cpl[c->cidx[c->pos[j]]] = letter;
}

static inline double objective(const ctx *c, double S, double W0, double beta, double gamma) {
    double mean = c->W > 0 ? S / c->W : -10.0;
    return W0 * mean - beta * W0 * kl(c) - (gamma > 0 ? gamma * c->nnull : 0);
}

/*
 * anneal: one restart. key (length Kx >= K) is the starting key and receives the best key
 * (value A = null). mode 1 = homophonic; mode 0 = simple substitution (permutation over Kx slots,
 * swaps only). Returns the best objective; out[0] = n-gram sum, out[1] = KL, out[2] = windows,
 * out[3] = null tokens.
 */
double anneal(const int32_t *ct, int n, int K, int Kx, int A, int N,
              const float *lm, const double *logq, int32_t *key,
              long iters, double T0, double T1, double beta, double gamma, int mode,
              uint64_t seed, double *out) {
    ctx c;
    memset(&c, 0, sizeof c);
    c.n = n; c.K = K; c.A = A; c.N = N; c.ct = ct; c.lm = lm; c.logq = logq;
    c.cpl = malloc(sizeof(int32_t) * (n + 1));
    c.cidx = malloc(sizeof(int) * (n + 1));
    c.pstart = calloc(Kx + 1, sizeof(int));
    c.pos = malloc(sizeof(int) * (n + 1));
    c.lc = calloc(A, sizeof(int));
    c.stamp = calloc(n + 1, sizeof(int));
    c.win = malloc(sizeof(int) * (n * 2 + 8));
    uint64_t rs = seed * 2654435761ULL + 88172645463325252ULL;
    if (!rs) rs = 1;
    int nulls_on = (gamma >= 0 && mode == 1);

    int *cnt = calloc(Kx, sizeof(int));
    for (int i = 0; i < n; i++) if (ct[i] >= 0) cnt[ct[i]]++;
    for (int s = 0; s < Kx; s++) c.pstart[s + 1] = c.pstart[s] + cnt[s];
    int *fill = calloc(Kx, sizeof(int));
    for (int i = 0; i < n; i++) if (ct[i] >= 0) { int s = ct[i]; c.pos[c.pstart[s] + fill[s]++] = i; }
    free(fill); free(cnt);

    int *cur = malloc(sizeof(int) * Kx), *best = malloc(sizeof(int) * Kx), *zero = calloc(Kx, sizeof(int));
    /* W0: windows when nothing is null */
    rebuild(&c, zero);
    double W0 = c.W > 0 ? c.W : 1;
    for (int s = 0; s < Kx; s++) cur[s] = (!nulls_on && key[s] >= A) ? 0 : key[s];
    double S = rebuild(&c, cur);
    double F = objective(&c, S, W0, beta, gamma);
    double bestF = F;
    memcpy(best, cur, sizeof(int) * Kx);
    double lr = (iters > 1 && T1 > 0 && T0 > 0) ? log(T1 / T0) / (double)(iters - 1) : 0;

    for (long it = 0; it < iters; it++) {
        double T = T0 * exp(lr * it);
        if (trace_buf && trace_every > 0 && it % trace_every == 0 && trace_len < trace_cap) {
            for (int s2 = 0; s2 < K; s2++) trace_buf[(long)trace_len * K + s2] = cur[s2];
            trace_len++;
        }
        double r = runif(&rs);
        if (nulls_on && r < 0.03) {
            /* null move: toggle one symbol between null and a letter, full rescore */
            int s = rint_(&rs, K);
            if (c.pstart[s + 1] == c.pstart[s]) continue;
            int old = cur[s];
            cur[s] = (old >= A) ? rint_(&rs, A) : A;
            double S2 = rebuild(&c, cur);
            double F2 = objective(&c, S2, W0, beta, gamma);
            double dF = F2 - F;
            if (dF >= 0 || (T > 0 && runif(&rs) < exp(dF / T))) {
                S = S2; F = F2;
                if (F > bestF) { bestF = F; memcpy(best, cur, sizeof(int) * Kx); }
            } else {
                cur[s] = old;
                S = rebuild(&c, cur);
            }
            continue;
        }
        int s, t = -1, a, b = -1;
        if (mode == 1 && r < 0.8) {
            s = rint_(&rs, K);
            if (c.pstart[s + 1] == c.pstart[s] || cur[s] >= A) continue;
            a = rint_(&rs, A);
            if (a == cur[s]) continue;
        } else {
            int lim = (mode == 1) ? K : Kx;
            s = rint_(&rs, lim); t = rint_(&rs, lim);
            if (s == t || cur[s] == cur[t] || cur[s] >= A || cur[t] >= A) continue;
            if (c.pstart[s + 1] == c.pstart[s] && c.pstart[t + 1] == c.pstart[t]) continue;
            a = cur[t]; b = cur[s];
        }
        c.stampv++; c.nwin = 0;
        collect(&c, s);
        if (t >= 0) collect(&c, t);
        double before = sumwin(&c);
        double klb = kl(&c);
        int olds = cur[s], oldt = (t >= 0) ? cur[t] : -1;
        setsym(&c, s, a, cur);
        if (t >= 0) setsym(&c, t, b, cur);
        double after = sumwin(&c);
        double kla = kl(&c);
        double scale = W0 / (c.W > 0 ? c.W : 1);
        double dF = scale * (after - before) - beta * W0 * (kla - klb);
        if (dF >= 0 || (T > 0 && runif(&rs) < exp(dF / T))) {
            S += after - before;
            F += dF;
            if (F > bestF) { bestF = F; memcpy(best, cur, sizeof(int) * Kx); }
        } else {
            if (t >= 0) setsym(&c, t, oldt, cur);
            setsym(&c, s, olds, cur);
        }
    }

    /* polish the best key: steepest single-symbol ascent (homophonic, incl. null toggles) or swaps (simple) */
    memcpy(cur, best, sizeof(int) * Kx);
    S = rebuild(&c, cur); F = objective(&c, S, W0, beta, gamma);
    int improved = 1, rounds = 0;
    while (improved && rounds++ < 50) {
        improved = 0;
        for (int s = 0; s < K; s++) {
            if (c.pstart[s + 1] == c.pstart[s]) continue;
            int orig = cur[s];
            if (mode == 1) {
                int bl = orig; double bF = F;
                for (int l = 0; l <= (nulls_on ? A : A - 1); l++) {
                    if (l == orig) continue;
                    double F2;
                    if (l >= A || orig >= A) {
                        cur[s] = l; double S2 = rebuild(&c, cur); F2 = objective(&c, S2, W0, beta, gamma);
                        cur[s] = orig; rebuild(&c, cur);
                    } else {
                        c.stampv++; c.nwin = 0; collect(&c, s);
                        double b0 = sumwin(&c), klb = kl(&c);
                        setsym(&c, s, l, cur);
                        double d = (W0 / (c.W > 0 ? c.W : 1)) * (sumwin(&c) - b0) - beta * W0 * (kl(&c) - klb);
                        setsym(&c, s, orig, cur);
                        F2 = F + d;
                    }
                    if (F2 > bF + 1e-9) { bF = F2; bl = l; }
                }
                if (bl != orig) {
                    cur[s] = bl; S = rebuild(&c, cur); F = objective(&c, S, W0, beta, gamma);
                    improved = 1;
                }
            } else {
                int bt = -1; double bd = 1e-9;
                for (int u = 0; u < Kx; u++) {
                    if (u == s || cur[u] == orig) continue;
                    c.stampv++; c.nwin = 0; collect(&c, s); collect(&c, u);
                    double b0 = sumwin(&c), klb = kl(&c);
                    int lu = cur[u];
                    setsym(&c, s, lu, cur); setsym(&c, u, orig, cur);
                    double d = (sumwin(&c) - b0) - beta * W0 * (kl(&c) - klb);
                    setsym(&c, u, lu, cur); setsym(&c, s, orig, cur);
                    if (d > bd) { bd = d; bt = u; }
                }
                if (bt >= 0) {
                    int lu = cur[bt]; setsym(&c, s, lu, cur); setsym(&c, bt, orig, cur);
                    S = rebuild(&c, cur); F = objective(&c, S, W0, beta, gamma);
                    improved = 1;
                }
            }
        }
    }
    if (F >= bestF) { bestF = F; memcpy(best, cur, sizeof(int) * Kx); }

    memcpy(key, best, sizeof(int) * Kx);
    S = rebuild(&c, best);
    out[0] = S; out[1] = kl(&c); out[2] = c.W; out[3] = c.nnull;
    free(c.cpl); free(c.cidx); free(c.pstart); free(c.pos); free(c.lc); free(c.stamp); free(c.win);
    free(cur); free(best); free(zero);
    return bestF;
}
