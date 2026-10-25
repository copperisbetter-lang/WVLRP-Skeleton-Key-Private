#!/bin/sh
set -eu
cat blender-5.2.3-linux-x64.tar.xz.part* > blender-5.2.3-linux-x64.tar.xz
printf '%s  %s\n' '78486c018b4443efe5e75ab54c290ed8c15abafd249b862c2c9ce2530a918eec' 'blender-5.2.3-linux-x64.tar.xz' | sha256sum -c -
