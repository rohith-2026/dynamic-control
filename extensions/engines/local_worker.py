import json,sys,os
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
r=json.load(sys.stdin)
if r['engine']=='openvino':
    import openvino_genai as g
    pipe=g.LLMPipeline(str(ROOT/'models'/r['model']),r['device'],PERFORMANCE_HINT='LATENCY',INFERENCE_PRECISION_HINT='f16' if r['device']=='GPU' else 'f32')
    result=pipe.generate([r['prompt']],max_new_tokens=r['tokens'],do_sample=False)
    answer=result.texts[0]; count=result.perf_metrics.get_num_generated_tokens()
else:
    os.environ.update(OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',HF_HOME=str(ROOT/'models/airllm/cache'),HF_HUB_OFFLINE='1')
    import psutil
    psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
    import torch
    from airllm import AutoModel
    torch.set_num_threads(1); torch.set_num_interop_threads(1)
    model=AutoModel.from_pretrained(r['model'],device='cpu',dtype=torch.float32,compression=None,max_seq_len=512,profiling_mode=False,prefetching=False,layer_shards_saving_path=str(ROOT/'models/airllm/qwen2.5-0.5b'))
    prompt=model.tokenizer.apply_chat_template([{'role':'user','content':r['prompt']}],tokenize=False,add_generation_prompt=True)
    ids=model.tokenizer(prompt,return_tensors='pt',truncation=True,max_length=384)['input_ids']
    with torch.inference_mode(): out=model.generate(ids,max_new_tokens=r['tokens'],do_sample=False,use_cache=True)
    seq=(out.sequences if hasattr(out,'sequences') else out)[0][ids.shape[-1]:]; answer=model.tokenizer.decode(seq,skip_special_tokens=True); count=len(seq)
print(json.dumps({'answer':answer,'tokens':int(count)},ensure_ascii=True))
