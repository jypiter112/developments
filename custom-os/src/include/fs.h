#ifndef FS_H
#define FS_H

#define FS_MAX_SIZE 2048
#define FS_MAGIC_ROOT (int)0x92
#define FS_MAGIC_FILE (int)0xC

struct fs_file {
  int magic;
  double size;
  // file name (varying sizes)
  // file data...
};

int fs_init();
struct fs_file *fs_createf(const char *, unsigned int);
int fs_writef(struct fs_file *, const char *data);
int fs_readf(const char *);
int fs_pwd();
int fs_creatd(const char *);
int fs_rm(const char *);
int fs_readmagic(void *);

#endif
