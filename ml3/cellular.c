#include <math.h>
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static const char *prog_basename(const char *path) {
    const char *slash = strrchr(path, '/');
    const char *bslash = strrchr(path, '\\');
    const char *p = slash > bslash ? slash : bslash;
    return p ? p + 1 : path;
}

static void win_errx(int eval, const char *prog, const char *fmt, ...) {
    va_list ap;
    fprintf(stderr, "%s: ", prog_basename(prog));
    va_start(ap, fmt);
    vfprintf(stderr, fmt, ap);
    va_end(ap);
    fprintf(stderr, "\n");
    exit(eval);
}

static double base_signal(double x, double y) {
    double t = x * x + y * y + x;
    t = cos(10.0 * t);
    t = (6.0 * t) / (1.0 + fabs(x) + 3.0 * fabs(y));
    t = t + cos(x / 3.0) - sin(y / 2.0);
    return t;
}

static double cellular_quality(double x, double y, const double p[4]) {
    double s = 0.5 * (base_signal(x + p[0], y + p[1]) +
                      base_signal(x + p[2], y + p[3]));
    s += base_signal(x + 1.0, y) + base_signal(x - 2.0, y + 2.0);
    return fabs(s);
}

int main(int argc, char **argv) {
    if (argc != 5) {
        win_errx(1, argv[0], "Wrong parameter number");
    }

    double p[4];
    for (int i = 0; i < 4; i++) {
        char *endptr = NULL;
        p[i] = strtod(argv[i + 1], &endptr);
        if (isnan(p[i]) || *endptr != '\0' || p[i] < 45.0 || p[i] > 50.0) {
            win_errx(1, argv[0], "Wrong parameter: %s", argv[i + 1]);
        }
        p[i] = (p[i] - 47.5) * 2.0;
    }

    printf("Cellular quality\n");
    printf(" dorms   : %.3f\n", cellular_quality(-1.07,  0.92, p));
    printf(" kitchen : %.3f\n", cellular_quality(-1.9,   0.61, p));
    printf(" showers : %.3f\n", cellular_quality(-0.5,   0.13, p));
    printf(" cluster : %.3f\n", cellular_quality( 1.11, -0.56, p));
    printf(" entrance: %.3f\n", cellular_quality( 0.1,  -0.05, p));

    return 0;
}
