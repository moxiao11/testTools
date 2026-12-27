/* MoGrade 自编。每个用例在独立进程中运行，检查整个目标区域。 */
#include <stdio.h>
#include <string.h>
#include <stdlib.h>

int copy_text(char *, size_t, const char *);

static int check(const char *src, size_t size, int ok) {
    unsigned char actual[1024], expected[1024];
    memset(actual, 0x71, sizeof actual);
    memcpy(expected, actual, sizeof actual);
    if (ok) memcpy(expected + 8, src, strlen(src) + 1);
    return copy_text((char *)actual + 8, size, src) == ok &&
           !memcmp(actual, expected, sizeof actual);
}

int main(int argc, char **argv) {
    if (argc != 2) return 2;
    char text[513];
    memset(text, 'a', sizeof text - 1);
    text[sizeof text - 1] = 0;
    int pass = 0;
    switch (atoi(argv[1])) {
    case 1: pass = check("systems", 20, 1); break;
    case 2: pass = check("", 1, 1); break;
    case 3: pass = check("hello", 6, 1); break;
    case 4: pass = check("hello", 5, 0) && check("hello", 2, 0) && check("hi", 3, 1); break;
    case 5: pass = check("", 0, 0) && check("a", 0, 0) && check("", 1, 1); break;
    case 6: pass = !copy_text(NULL, 5, "hi") && check(NULL, 8, 0) && check("hi", 8, 1); break;
    case 7: pass = check("字节", 7, 1) && check("字节", 6, 0); break;
    case 8: pass = check(text, 513, 1) && check(text, 512, 0); break;
    }
    if (pass) puts("OK");
    return pass ? 0 : 1;
}
