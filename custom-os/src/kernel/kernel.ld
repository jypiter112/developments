ENTRY(_start)

SECTIONS {
    . = 0x1000;

    .text   : { *(.text*) }
    .rodata : { *(.rodata*) }
    .data   : { *(.data*) }
    .bss    : { __bss_start = .;
                *(COMMON) *(.bss*)
                __bss_end = .; 
              }

    /DISCARD/ : { *(.eh_frame*) *(.note*) *(.comment) }
}

/* KERNEL_ADDR + KERNEL_MAX_SIZE in include/memory.h */
ASSERT(__bss_end <= 0x3800, "kernel exceeds KERNEL_MAX_SIZE");
