#!/bin/bash
set -e

# 1. Remove old image if it exists
if [ -f data.img ]; then
    rm data.img
fi

# 2. Create a empty file (~100 MB) filled with zeros
dd if=/dev/zero of=data.img bs=512 count=202480

# 3. Format the file as an ext2 filesystem (simplest native Linux filesystem)
mkfs.ext2 -F data.img

# 4. Create a temporary folder to mount the image
mkdir -p mnt_point

# 5. Mount the filesystem image to the folder
sudo mount -o loop data.img mnt_point

# 6. Write your files/sectors into the mounted filesystem
echo "hello sector 0" | sudo tee mnt_point/file1.txt > /dev/null
echo "hello sector 1" | sudo tee mnt_point/file2.txt > /dev/null

# 7. Unmount the filesystem image clean up
sudo umount mnt_point
rmdir mnt_point

echo "Filesystem successfully created and populated!"