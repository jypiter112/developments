#include "fs.h"
#include "klib.h"
#include "memory.h"
// RAMFS
static int *fs_rootp; // acts as magic too
static void *fs_tail; // first file location

int fs_init() {
  fs_rootp = (int *)kmalloc((size_t)FS_MAX_SIZE);
  *fs_rootp = FS_MAGIC_ROOT;
  *fs_tail = (void *)(fs_rootp + sizeof(int));
  return 0;
}
/* Creates a new file
 *
 * @param: const char* filename
 * @param unsigned int fsize
 *
 * @pre: filename != null && fsize > 8
 * @post: RETURN(pointer to new file) or, 0 on error
 * @except: throws kerror and returns 0
 */
struct fs_file *fs_createf(const char *filename, unsigned int fsize) {
  if (fsize < 8) {
    kerror("fs fsize < 8\n");
    return 0;
  }
  struct fs_file new_file;
  new_file.magic = FS_MAGIC_FILE;
  new_file.size = fsize;
  kmemcpy(&new_file, fs_tail, sizeof(new_file));

  // copy filename to file location in memory
  kmemcpy((fs_tail + sizeof(new_file)), filename, kstrlen(filename + 1));
  kmemcpy((fs_tail + sizeof(new_file) + 1), 0, 1); // null terminator

  // move pointer
  if (*(int *)fs_tail + fsize > FS_MAX_SIZE) {
    kerror("fs overflow\n");
    return 0;
  }
  // move fs_tail
  fs_tail += fsize;
  // returns pointer to new file
  return (struct fs_file *)(fs_tail - fsize);
}

int fs_writef(struct fs_file *fp, void *datap, unsigned int fsize) {
  kmemcpy(fp, datap, fsize);
  return 0;
}
int fs_readmagic(void *p) { return *(int *)p; }
