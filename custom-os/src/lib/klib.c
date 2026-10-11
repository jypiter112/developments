#include "klib.h"
#include "jyp.h"
#include "keyboard.h"
#include "vga.h"
#include "ide.h"
#include <stdint.h>

void kgetline(char *buf, int max) {
  int len = 0;
  for (;;) {
    char c = kbd_getc();
    if (c == '\n') {
      vga_putc('\n', 0x0F);
      buf[len] = 0;
      return;
    } else if (c == '\b') {
      if (len > 0) {
        len--;
        vga_putc('\b', 0x0F);
      }
    } else if (len < max - 1) {
      buf[len++] = c;
      vga_putc(c, 0x0F);
    }
  }
}
// passes to vga_clear()
void kcls(){
  vga_clear();
}

// returns 1 when equal, 0 when not equal
int kstrcmpr(const char *s1, const char *s2, size_t strlen) {
  if(kstrlen(s1) != kstrlen(s2)){
    return 0;
  }
  for (size_t i = 0; i < strlen; i++) {
    if (s1[i] != s2[i]) {
      return 0;
    }
  }
  return 1;
}
// returns the length of the string
int kstrlen(const char *s) {
  int len = 0;
  while (s[len] != 0) {
    len++;
  }
  return len;
}

// unsafe, prints with default color = grey
void kprintf(const char* str){
  const uint8_t color = 0x0F; 
  vga_puts(str, color);
}
// unsafe, kprintf with color
void kprintfc(const char* str, const uint8_t clr){
  vga_puts(str, clr);
}

void kprint_help_msg(){
  kprintf("Help? Available commands\n");
  kprintf("help - help\n");
  kprintf("cls - clears the screen\n");
  kprintf("jpy - jyp\n");
  kprintf("testread - reads drive1 sector0 and sectro1\n");
}
// to be implemented more
void kerror(const char* msg){
  kprintfc(msg, 0x04); // 0x04 = red i think
}

// returns 0 on success, -1 on fail
// TODO: implement implementation, so far just a text function that prints stuff to screen
int read_drive(uint8_t drive, uint32_t lba, uint32_t n){
  uint8_t buf[n*SECTOR_SIZE];
  if(ide_read_s(DRIVE_SLAVE, 0, n, buf) < 0){
    kerror("Error reading DRIVE_SLAVE.\n");
    return -1;
  }
  // print sector 0 and sector 1
  kprintf("Sector0:\n");
  for(int i = 0; i <= 511; i++){
    vga_putc(buf[i], 0x0F);
  }
  kprintf("\n\nSector1:\n");

  for(int i = 512; i < (n*SECTOR_SIZE); i++){
    vga_putc(buf[i], 0x0F);
  }
  kprintf("\n");
  return 0;
}

// TODO: move to some input handler

void khandle_input(const char *input) {
  const int input_len = kstrlen(input);
  if (input_len == 0) {
    return;
  }
  if(kstrcmpr(input, "help", input_len)){
    kprint_help_msg();
    return;
  }
  // implement something better than this...
  if (kstrcmpr(input, "jyp", input_len)) {
    do_jyp();
    return;
  }
  if(kstrcmpr(input, "cls", input_len)){
    kcls();
    return;
  }
  if(kstrcmpr(input, "testread", input_len)){
    read_drive(1, 0, 2);
    return;
  }
  else {
    kprintf("Unknown command\n");
  }
}



// Memory management
// Move to mem.h in the future


/*
* Function: copies n bytes from src to dest
* src lib/klib.c
* 
* @param dest: destination pointer
* @param src: source pointer
* @param n: number of bytes to copy
* 
* @except: returns 0
*/
void *kmemcpy(void *dest, const void *src, size_t n){
  if(dest == 0 || src == 0 || n == 0){
    return 0;
  }

  char* d = (char*)dest;
  const char* s = (const char*)src;

  // forward copy
  for(size_t i = 0; i < n; i++){
    d[i] = s[i];
  }
  return dest;
}

void khlt(){
  __asm__ volatile("hlt");
}
void kinterrupt(){
  __asm__ volatile ("cli" : : : "memory");
}
void kpanic(const char* msg){
  kinterrupt();
  kprintfc("KERNEL PANIC\n", 0x04);
  kprintfc(msg, 0x04);
  // stack trace here or something
  for(;;) khlt(); // infinite hlt
}