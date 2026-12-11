from pathlib import Path
root = Path(__file__).resolve().parent
statement = "import {initial,decide,TUNING,angles,clamp,wrap} from './decision.mjs';"
page = (root/'lab.html').read_text(encoding='utf-8')
assert page.count(statement) == 1
(root/'캐치볼-모션-3단계-판단실험실.html').write_text(
    page.replace(statement, (root/'decision.mjs').read_text(encoding='utf-8')), encoding='utf-8')
