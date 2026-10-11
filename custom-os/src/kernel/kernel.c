#include "klib.h"
#include "memory.h"

// kernel_init
void kernel_init(){
  // places the initial pfa stack at BOOT_PFA_ADDR
  pfa_init();
  kprintf("pfa stack initialized\n");
}

void kmain(void) {
  kernel_init();

  char line[64];
  
  kcls();
  kprintf("Hello from jypiter 112 kernel!\n");
  kprintf("Waiting input...\n\n");

  for (;;) {
    kprintfc("> ", 0x0E);
    kgetline(line, sizeof(line));
    khandle_input(line);
  }
}
