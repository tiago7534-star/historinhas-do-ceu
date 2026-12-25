# bash junta.sh pt Nome.mp4  -> junta blocos + som; arquivo com menos de 95 MB
G=$1; O=$2; python3 som.py $G || exit 1; awk -v g=$G '{print "file b_" g "_" $1 ".mp4"}' fila.txt > li_$G.txt
D=$(python3 -c "import json;print(json.load(open('tl.json'))['$G']['total'])"); K=$(python3 -c "print(min(4000,int((90e6*8/$D-192000)/1000)))")
ffmpeg -y -loglevel error -f concat -safe 0 -i li_$G.txt -i som_$G.wav -map 0:v -map 1:a -r 24 -c:v libx264 -preset fast -b:v ${K}k -maxrate 4500k -bufsize 9000k -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart -metadata:s:a:0 language=$([ $G = pt ] && echo por || echo eng) "$O"
ffprobe -v error -show_entries stream=codec_name,nb_frames,duration -of csv=p=0 "$O"; ls -la "$O"
