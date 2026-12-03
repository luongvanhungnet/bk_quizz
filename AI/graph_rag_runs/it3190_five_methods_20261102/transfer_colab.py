part_index=0
with export_path.open('rb') as f:
 f.seek(part_index*part_size)
 block=f.read(part_size)
print(json.dumps(dict(part_index=part_index,bytes=len(block),sha256=hashlib.sha256(block).hexdigest(),payload_base64=base64.b64encode(block).decode())))
