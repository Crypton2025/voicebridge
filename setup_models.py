"""Download pinned public Apache-2.0 OPUS-MT weights. No customer text is sent."""
from pathlib import Path
import hashlib
from concurrent.futures import ThreadPoolExecutor
from urllib.request import urlretrieve
ROOT=Path(__file__).resolve().parent / 'models'
MODELS={'ru-he':'06869e8c228d06743b6e2eacf7ff5c9ecbf81536','he-ru':'a4cad546197d81e810966253f9c23d37be5d08f3'}
FILES=('config.json','generation_config.json','source.spm','target.spm','special_tokens_map.json','tokenizer_config.json','vocab.json','pytorch_model.bin','README.md')
HASHES={'he-ru/README.md': '1998054901b6ddb2b690644710f5449d3632b24e8ff51298a2f48e641291a068', 'he-ru/config.json': '19e004b2ba2cbede6c05d9912044badfaa94d2ee4bd608cb0bdd2951ccdd29cf', 'he-ru/generation_config.json': '3de77ac07b0237667b49787dd2cd4ecd9898546d672494cad38fd17def72972b', 'he-ru/pytorch_model.bin': '0b6d12ea07dc89a4da64ea88f20d02916dabc43982ce4efded6c7d09e09bdad8', 'he-ru/source.spm': 'cf1c930cecdcb82b705630c06e221754e97ed80e142b751dedbf2ff442a801ab', 'he-ru/special_tokens_map.json': '09059cedc26bc46bc09a52f05b92d4922e11917e87f3b92059bb1a63a59ab2c4', 'he-ru/target.spm': '43fa5161df132ee483aff1e0063c86c4e00079608c6f12b0c96612203a330663', 'he-ru/tokenizer_config.json': '40d53d84bfe9948775c45db85dcf42126a1b98de6d6296e9b1e196baf4c6ca69', 'he-ru/vocab.json': 'e4cca78c754d188f12108c1e2f3d108a4b4a970a0cf2959c92b0fffe2c074615', 'ru-he/README.md': '39a7bc90488498a4021db4fc572466cc21f34907e62b6e9dd191116a3221597f', 'ru-he/config.json': '1d32b747e026a3c8e21fee68807568baad768b67b35d9cbf2d6b34de368f7c2c', 'ru-he/generation_config.json': '3de77ac07b0237667b49787dd2cd4ecd9898546d672494cad38fd17def72972b', 'ru-he/pytorch_model.bin': '7628a369da4c8df8b8342d52925f72d96f41295fd463ca92844c30f249a9a727', 'ru-he/source.spm': '43fa5161df132ee483aff1e0063c86c4e00079608c6f12b0c96612203a330663', 'ru-he/special_tokens_map.json': '09059cedc26bc46bc09a52f05b92d4922e11917e87f3b92059bb1a63a59ab2c4', 'ru-he/target.spm': 'cf1c930cecdcb82b705630c06e221754e97ed80e142b751dedbf2ff442a801ab', 'ru-he/tokenizer_config.json': '4c1ddc863a3cafb9a67b1555832ad5130333a134430a048c8fef68d6a2137937', 'ru-he/vocab.json': 'e4cca78c754d188f12108c1e2f3d108a4b4a970a0cf2959c92b0fffe2c074615'}
def valid(path, key):
    if not path.is_file():return False
    with path.open("rb") as stream:return hashlib.file_digest(stream,"sha256").hexdigest()==HASHES[key]
def fetch(job):
 pair,revision,file=job
 d=ROOT/pair;d.mkdir(parents=True,exist_ok=True);target=d/file
 key=f"{pair}/{file}"
 if valid(target,key):return
 tmp=target.with_suffix(target.suffix+'.part');url=f'https://huggingface.co/Helsinki-NLP/opus-mt-{pair}/resolve/{revision}/{file}'
 urlretrieve(url,tmp)
 if not valid(tmp,key):
  tmp.unlink(missing_ok=True);raise RuntimeError(f"Hash mismatch: {key}")
 tmp.replace(target)
 print(f'{pair}/{file}: {target.stat().st_size}',flush=True)
if __name__=='__main__':
 with ThreadPoolExecutor(4) as pool:list(pool.map(fetch,[(k,v,f) for k,v in MODELS.items() for f in FILES]))
 print('Models ready.')
