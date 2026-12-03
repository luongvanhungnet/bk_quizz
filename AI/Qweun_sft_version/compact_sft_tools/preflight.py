"""Pinned offline Qwen tokenizer preflight; no weights, no truncation, assistant-only loss."""
import argparse
from collections import Counter
from pathlib import Path
import sys
from core import *

def preflight(export_path, tokenizer_path, max_length=4096):
    export_path=Path(export_path);tokenizer_path=Path(tokenizer_path)
    manifest=read(export_path/'manifest.json')
    for name,wanted in manifest['files_sha256'].items():
        if sha(export_path/name)!=wanted:raise ValueError('Export changed: '+name)
    pinned = REPO/'AI/Qweun_sft_version/model_comparisons/four_way_20261025/returned_cpt_sft'
    done = read(pinned/'completed.json')
    tokenizer_names = ['tokenizer.json','tokenizer_config.json','chat_template.jinja','merges.txt','vocab.json','special_tokens_map.json','added_tokens.json']
    for name in tokenizer_names:
        if sha(tokenizer_path/name) != done['outputs_sha256']['adapter/'+name]:
            raise ValueError('Tokenizer does not match pinned Qwen3 artifact: '+name)
    # Reuse the audited existing assistant/EOS masking implementation.
    sys.path.insert(0,str(REPO/'AI/Qweun_sft_version/data_preparation'))
    from prepare_sft import encode_example, length_statistics
    from transformers import AutoTokenizer
    tok=AutoTokenizer.from_pretrained(str(tokenizer_path),local_files_only=True,trust_remote_code=False)
    tok.chat_template=(tokenizer_path/'chat_template.jinja').read_text(encoding='utf-8')
    if tok.eos_token!='<|im_end|>':raise ValueError('Expected native Qwen chat tokenizer')
    tokenized={};bad=[];groups={}
    for split in ['train','validation','test']:
        chats=rows(export_path/(split+'.messages.jsonl'));metadata=rows(export_path/(split+'.metadata.jsonl'))
        if len(chats)!=len(metadata):raise ValueError('Chat/metadata row mismatch')
        tokenized[split]=[]
        for chat,meta in zip(chats,metadata,strict=True):
            group=meta['source_group']
            if group in groups and groups[group]!=split:raise ValueError('Cross-split knowledge group')
            groups[group]=split
            row=encode_example(tok,chat,meta['id'])
            if len(row['input_ids'])>max_length:bad.append({'id':meta['id'],'tokens':len(row['input_ids'])})
            tokenized[split].append(row)
    report={'model':'Qwen/Qwen3-1.7B','revision':'70d244cc86ccca08cf5af4e1e306ecf908b1ad5e',
            'tokenizer_path':str(tokenizer_path),'tokenizer_sha256':{p.name:sha(p) for p in tokenizer_path.iterdir() if p.name in ['tokenizer.json','tokenizer_config.json','chat_template.jinja','merges.txt','vocab.json','special_tokens_map.json','added_tokens.json']},
            'max_length':max_length,'truncation':False,'loss_mask':'assistant content and im_end only; prompt/empty think/padding excluded',
            'statistics':{s:length_statistics(r) for s,r in tokenized.items()},'overlength':bad,
            'pinned_tokenizer_verified':True,'technical_preflight_pass':not bad,'semantic_quality_proven':False,'training_started':False}
    write(export_path/'tokenization_report.json',report)
    if bad:raise ValueError('Overlength examples are blocked, not truncated')
    folder=export_path/'tokenized'
    if folder.exists():raise ValueError('Tokenized output exists; use immutable new export')
    folder.mkdir()
    for split,data in tokenized.items():write_rows(folder/(split+'.jsonl'),data)
    write(folder/'manifest.json',{'tokenization_report_sha256':sha(export_path/'tokenization_report.json'),
         'files_sha256':{p.name:sha(p) for p in folder.iterdir()},'training_started':False})
    return report

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--export',dest='export_path',type=Path,required=True)
    p.add_argument('--tokenizer',type=Path,required=True);p.add_argument('--max-length',type=int,default=4096);a=p.parse_args()
    print(canonical(preflight(a.export_path,a.tokenizer,a.max_length)))
