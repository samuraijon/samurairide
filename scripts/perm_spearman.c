/* Permutation null for one Spearman correlation.
 *
 * Usage: perm_spearman PERMUTATIONS SEED < stdin
 * stdin: n, then n x-ranks, then n y-ranks (whitespace separated)
 * stdout: "<hits> <permutations> <observed>"
 *
 * The Python screen asks for 10,000 shuffles on every reported pair. Doing that
 * in CPython takes about a minute per pair; this helper does it in a fraction of
 * a second and the algorithm is the same Fisher-Yates shuffle.
 */
#include <math.h>
#include <stdio.h>
#include <stdlib.h>

static unsigned long long state = 88172645463325252ULL;

static double next_unit(void) {
    state ^= state << 13;
    state ^= state >> 7;
    state ^= state << 17;
    return (double)(state >> 11) * (1.0 / 9007199254740992.0);
}

static void shuffle(double *v, int n) {
    for (int i = n - 1; i > 0; i--) {
        int j = (int)(next_unit() * (i + 1));
        double t = v[i];
        v[i] = v[j];
        v[j] = t;
    }
}

int main(int argc, char **argv) {
    if (argc < 3) {
        fprintf(stderr, "usage: perm_spearman PERMUTATIONS SEED < ranks\n");
        return 2;
    }
    long perms = atol(argv[1]);
    state = strtoull(argv[2], NULL, 10);
    if (!state) state = 1;

    int n = 0;
    if (scanf("%d", &n) != 1 || n < 3) {
        fprintf(stderr, "bad n\n");
        return 2;
    }
    double *x = malloc(sizeof(double) * (size_t)n);
    double *y = malloc(sizeof(double) * (size_t)n);
    for (int i = 0; i < n; i++) {
        if (scanf("%lf", &x[i]) != 1) return 2;
    }
    for (int i = 0; i < n; i++) {
        if (scanf("%lf", &y[i]) != 1) return 2;
    }

    double mx = 0.0, my = 0.0;
    for (int i = 0; i < n; i++) { mx += x[i]; my += y[i]; }
    mx /= n; my /= n;
    double sx = 0.0;
    for (int i = 0; i < n; i++) { double d = x[i] - mx; sx += d * d; }

    double sxy = 0.0;
    for (int i = 0; i < n; i++) sxy += (x[i] - mx) * (y[i] - my);
    double sy = 0.0;
    for (int i = 0; i < n; i++) { double d = y[i] - my; sy += d * d; }
    double observed = fabs(sxy / sqrt(sx * sy));

    long hits = 0;
    for (long p = 0; p < perms; p++) {
        shuffle(y, n);
        sxy = 0.0;
        for (int i = 0; i < n; i++) sxy += (x[i] - mx) * (y[i] - my);
        sy = 0.0;
        for (int i = 0; i < n; i++) { double d = y[i] - my; sy += d * d; }
        double rho = fabs(sxy / sqrt(sx * sy));
        if (rho >= observed) hits++;
    }
    printf("%ld %ld %.6f\n", hits, perms, observed);
    free(x);
    free(y);
    return 0;
}
