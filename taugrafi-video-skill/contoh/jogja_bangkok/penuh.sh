cd /tmp/claude-0/s/929158380875/scratchpad/bangkok3; export M=/home/user/taugrafi-skill/taugrafi-video-skill/alat TMPDIR=/dev/shm/tmp; mkdir -p /dev/shm/tmp; : > render.log
for W in 3 3 2 2; do mkdir -p /dev/shm/tmp; BAGIAN=bagian bash $M/sangar/render_bertahap.sh . utama.mp4 8 $W >> render.log 2>&1 && [ -s utama.mp4 ] && break; echo ulang >> render.log; sleep 5; done; tail -1 render.log; [ -s utama.mp4 ] || exit 1
bash gabung.sh
