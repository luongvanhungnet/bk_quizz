from pathlib import Path
import json,zipfile,hashlib,subprocess,math,base64
R=Path('/content/bkquiz_it3190_five_20261102')
assert (R/'results/completed.json').is_file(), 'Generation not completed'
assert proc.poll()==0, 'Generation launcher not successful'
(R/'pip-freeze.txt').write_text(subprocess.run(['/content/bkquiz_it3190_five_env/bin/python','-m','pip','freeze'],capture_output=True,text=True,check=True).stdout)
export_path=Path('/content/it3190_five_results.zip')
with zipfile.ZipFile(export_path,'w',zipfile.ZIP_DEFLATED) as z:
 for p in R.rglob('*'):
  if p.is_file() and '__pycache__' not in p.parts:z.write(p,p.relative_to(R))
part_size=196608
metadata=dict(bytes=export_path.stat().st_size,sha256=hashlib.sha256(export_path.read_bytes()).hexdigest(),parts=math.ceil(export_path.stat().st_size/part_size),part_size=part_size)
print(json.dumps(metadata))
