import sys, json, subprocess, soundfile as sf
sys.path.insert(0,'../apw'); from voice import say
from kokoro_onnx import Kokoro
k=Kokoro('../tts/kokoro-v1.0.onnx','../tts/voices-v1.0.bin')
L=["On the eleventh of December, a letter leaked from South Africa's embassy in Washington. It offered America first call on four strategic metals.",
"There was one problem.",
"South Africa sits on the richest platinum and chrome deposits on Earth.",
"But the biggest buyer of its chrome is not America. It is China.",
"And up to thirty one billion dollars of American gas.",
"South Africa mines about seventy percent of the world's platinum.",
"So who really holds the cards?"]
d=[]
for i,s in enumerate(L):
  a,sr=say(k,s,speed=0.97); sf.write(f'v{i}_raw.wav',a,sr)
  subprocess.run(['bash','../apw/master_vo.sh',f'v{i}_raw.wav',f'v{i}.wav'],check=True)
  d.append(round(len(a)/sr,2))
json.dump(d,open('vo.json','w')); print(d)
