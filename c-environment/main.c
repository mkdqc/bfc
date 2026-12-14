#include "bf.h"
#include <stdio.h>

// For a possible eventual complete compiler if i become masochist and want to generate .o files myself
// clang-format off
// char elf_header[] = {
//     0x7F, 0x45, 0x4c, 0x46, /* Magic Number & ELF */
//     0x02 /* 64 bits format */,
//     0x01 /* Little endian */,
//     0x01 /* Elf version 1 */,
//     0x03 /* Our target is Linux */,
//     0x00 /* ABI Extra specification what idk */,
//     0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00 /* Literally useless padding */,
//     0x02, 0x0 /* This is an executable yessir */,
//     0x3E, 0x0 /* x86_64 */,
//     0x01, 0x0, 0x0, 0x0 /* Elf version 1 again? */,
//     0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00 /* Entry point to be initialized soon */,
//     0x40, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00 /* Points to the start of the program header table i.e. right after this header*/,
//     0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00 /* Points to the start of the section header table ; To be intialized soon*/,
//     0x00, 0x00, 0x00, 0x00 /* Flags idk what they do & they wont tell me */,
//     0x64, 0x00 /* The size of the header */,
//     0x38, 0x0 /* The size of a program header entry */,
//     0x00, 0x00 /* The number of entries in the program header table */,
//     0x00, 0x00 /* The size of a section header entry */,
//     0x00, 0x00 /* The number of entries in the section header table */,
//     0x00, 0x00 /* The index of the section header table entry that contains the section names */,
// };
// clang-format on

int
main()
{
    tape_init(); // NOTE: IMPORTANT

    printf("The beginning of the virtual tape is at %p\n", tape_ptr());

    // Echoes a character
    comma();
    dot();

    // Exit normally
    return 0;
}
