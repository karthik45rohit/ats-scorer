import os
from resume_parser.parser import parse_resume

path = os.path.join('uploads', 'megha_resume_2_1[1].docx')
parsed = parse_resume(path)
with open('debug_text.txt', 'w', encoding='utf-8') as f:
    f.write(parsed['full_text'])
