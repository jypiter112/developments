#ifndef KLIB_H
#define KLIB_H
#include <stdint.h>
//#include <stddef.h> // for size_t
typedef unsigned int size_t;

/*
 * Function: replace libc with own implementation
 * src lib/klib.c
 */
void kgetline(char *, int);
void kprintf(const char*);
void kprintfc(const char*, const uint8_t);
int kstrcmpr(const char *, const char *, size_t);
int kstrlen(const char *);
void kcls();
void khandle_input(const char *);
void kerror(const char*);
int read_drive(uint8_t, uint32_t, uint32_t);

// asm stubs
void khlt();
void kinterrupt();
void kpanic(const char* msg);

// Memory management
void *kmemcpy(void *, const void *, size_t);
#endif
