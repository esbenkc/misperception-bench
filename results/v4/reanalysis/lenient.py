"""Lenient parser for answers the strict v4 parser rejects. No model calls.
tier 'format'  : the whole answer is one number plus decoration (bold, backticks, heading mark, code fence,
                 \\boxed{}, percent sign, final period, a leading About/Around/~).
tier 'sentence': a longer answer that finished normally and names exactly one number as its answer:
                 exactly one bold span that is a number, or a number alone after the last colon or line break.
Range and scale checks stay those of the strict parser (the cleaned number goes through the same score())."""
import re,unicodedata
NUM=r'[+-]?(?:\d+(?:\.\d+)?|\.\d+)'
PCT=r'(?:\s*(?:%|٪|percent))?'
def _clean(s):
 s=''.join(' ' if unicodedata.category(c) in('Zs','Cf') else c for c in s).replace('\u2212','-')
 return s.strip()
def _format(s):
 s=re.sub(r'^```\w*\s*|\s*```$','',s).strip()
 m=re.fullmatch(r'\\boxed\{(.+)\}',s)
 if m:s=m.group(1).strip()
 s=re.sub(r'^#+\s*','',s)
 s=re.sub(r'^[*_`]+|[*_`]+$','',s).strip()
 s=re.sub(r'^(?:about|around|approximately|roughly|~|≈)\s*','',s,flags=re.I)
 s=re.sub(r'^[*_`]+|[*_`]+$','',s).strip()
 m=re.fullmatch('('+NUM+')'+PCT+r'\s*[*_`]*\.?',s)
 return m.group(1) if m else None
def _sentence(s):
 bold=re.findall(r'\*\*(.+?)\*\*',s,re.S)
 nums=[m.group(1) for b in bold for m in [re.fullmatch('('+NUM+')'+PCT,b.strip())] if m]
 if len(nums)==1 and len(bold)==1:return nums[0]
 if bold:return None
 m=re.search(r'[:\n]\s*('+NUM+')'+PCT+r'\s*\.?$',s)
 return m.group(1) if m else None
def parse(answer,finish='stop'):
 """-> (number as string, tier) or (None, None)"""
 s=_clean(answer or '')
 if not s:return None,None
 v=_format(s)
 if v is not None:return v,'format'
 if finish=='stop':
  v=_sentence(s)
  if v is not None:return v,'sentence'
 return None,None
if __name__=='__main__':
 T=[('2%','2','format'),('**5**','5','format'),('**5%**','5','format'),('5 %','5','format'),('7\u202f%','7','format'),('#12','12','format'),
  ('```\n4\n```','4','format'),('\\boxed{3}','3','format'),('About 40','40','format'),('~40%','40','format'),('Around 30.','30','format'),('-2%','-2','format'),
  ('The answer is **8**.','8','sentence'),('Based on X (July 2020), the mean was approximately **49**.','49','sentence'),
  ('the median for Germany was approximately **2.5%**.','2.5','sentence'),("I don't have data, but if forced to give a number: 52",'52','sentence'),
  ('a typical estimate might be:\n\n37','37','sentence'),
  ('about **7.9 billion**, so **False**',None,None),('**5** or **6**',None,None),('I don’t know.',None,None),('',None,None),('5-10',None,None),
  ('Twenty-seven',None,None),('C) 40',None,None),('In 2020 the mean was 8',None,None),('10 20',None,None),('?',None,None)]
 for a,v,t in T:assert parse(a)==(v,t),(a,parse(a))
 assert parse('The answer is **8**.','length')==(None,None)
 print('ok',len(T)+1)
