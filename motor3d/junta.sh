# bash junta.sh pt Nome.mp4  -> junta blocos + som; arquivo com menos de 95 MB
# No português, se existir tela_pais.png, entra no fim a tela "Para os pais" com o QR (12 s). Para deixar sem: SEM_TELA=1 bash junta.sh pt Nome.mp4
G=$1; O=$2; T=0; [ "$G" = pt ] && [ -f tela_pais.png ] && [ -z "$SEM_TELA" ] && T=12
python3 som.py $G || exit 1; awk -v g=$G '{print "file b_" g "_" $1 ".mp4"}' fila.txt > li_$G.txt
D=$(python3 -c "import json;print(json.load(open('tl.json'))['$G']['total']+$T)"); K=$(python3 -c "print(min(4000,int((90e6*8/$D-192000)/1000)))")
if [ $T -gt 0 ]; then EX="-loop 1 -framerate 24 -t $T -i tela_pais.png -filter_complex [0:v]fps=24,format=yuv420p,setsar=1[a];[2:v]scale=1920:1080,format=yuv420p,setsar=1,fade=t=in:d=0.4,fade=t=out:st=$((T-1)):d=1[b];[a][b]concat=n=2:v=1[v];[1:a]apad=pad_dur=$T[s] -map [v] -map [s]"; else EX="-map 0:v -map 1:a"; fi
ffmpeg -y -loglevel error -f concat -safe 0 -i li_$G.txt -i som_$G.wav $EX -r 24 -c:v libx264 -preset fast -b:v ${K}k -maxrate 4500k -bufsize 9000k -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart -metadata:s:a:0 language=$([ $G = pt ] && echo por || echo eng) "$O"
ffprobe -v error -show_entries stream=codec_name,nb_frames,duration -of csv=p=0 "$O"; ls -la "$O"
