#ifndef FS_H
#define FS_H

int fs_init();
int fs_createf(const char*);
int fs_readf(const char*);
int fs_pwd();
int fs_creatd(const char*);
int fs_rm(const char*);

#endif