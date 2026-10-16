#include "klib.h"
#include "memory.h"
#include "ide.h""

// kernel_init
void kinit(){
  // places the initial pfa stack at BOOT_PFA_ADDR
  pfa_init();
  kprintf("pfa stack initialized\n");
}

int kruntest(){

  return 1;
}

void kmain(void) {
  kinit();

  char line[64];
  
  kcls();
  kprintf("Hello from jypiter 112 kernel!\n");
  kprintf("Waiting input...\n\n");

  int r = kruntest();
  if(!r){
    kprintf("Test failed\n");
  }

  for (;;) {
    kprintfc("> ", 0x0E);
    kgetline(line, sizeof(line));
    khandle_input(line);
  }
}
