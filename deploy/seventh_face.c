#include <errno.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <time.h>
#include <unistd.h>

struct round_state {
    char name[32];
    uint32_t dice;
};

_Static_assert(offsetof(struct round_state, dice) == 32, "unexpected layout");
_Static_assert(sizeof(struct round_state) == 36, "unexpected padding");

/* Read binary input too; a newline ends the name. No terminator is appended. */
static int read_name(char *destination, size_t limit) {
    for (size_t i = 0; i < limit; ++i) {
        unsigned char byte;
        ssize_t count;
        do {
            count = read(STDIN_FILENO, &byte, 1);
        } while (count < 0 && errno == EINTR);
        if (count < 0) return -1;
        if (count == 0 || byte == '\n') return 0;
        destination[i] = (char)byte;
    }
    return 0;
}

static int prize(void) {
    char flag[256];
    FILE *file = fopen("flag.txt", "r");
    if (file == NULL || fgets(flag, sizeof(flag), file) == NULL) {
        if (file != NULL) fclose(file);
        puts("The prize is missing. Contact the organizer.");
        return 1;
    }
    fclose(file);
    puts("JACKPOT! The seventh face is yours:");
    puts(flag);
    return 0;
}

int main(void) {
    struct round_state game = {0};
    setvbuf(stdout, NULL, _IONBF, 0);
    srand((unsigned)time(NULL) ^ (unsigned)getpid());
    game.dice = (uint32_t)(rand() % 6 + 1);

    puts("=== THE SEVENTH FACE ===");
    puts("One ordinary die. Roll a seven and claim the prize!");
    puts("The dealer has rolled your die. Sign the score sheet.");
    printf("Your name: ");

    /* The score sheet size was mistaken for the name field size. */
    if (read_name(game.name, sizeof(game)) < 0) return 1;

    printf("Your roll: %u\n", (unsigned)game.dice);
    if (game.dice == 7) return prize();
    puts("No prize this time. The house always wins!");
    return 0;
}
