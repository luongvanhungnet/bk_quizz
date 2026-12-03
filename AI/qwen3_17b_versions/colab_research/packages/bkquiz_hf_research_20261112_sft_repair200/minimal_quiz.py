"""One source, one question. Backend owns presentation and citation fields."""
import json
import random
import re
import unicodedata
from pydantic import BaseModel, ConfigDict, Field, model_validator

MINIMAL_INSTRUCTION = ('Chỉ dựa vào tài liệu để tạo một câu trắc nghiệm có một đáp án đúng và ba đáp án sai rõ ràng. '
    'Trả JSON {"question":"...","answer":"...","distractors":["...","...","..."]}; '
    'nếu thiếu dữ kiện cho yêu cầu thì trả null. Không thêm văn bản.')


def normalize(value):
    return re.sub(r'\s+',' ',unicodedata.normalize('NFKC',value)).strip().casefold()


class MinimalQuestion(BaseModel):
    model_config = ConfigDict(extra='forbid',str_strip_whitespace=True)
    question: str = Field(min_length=1,max_length=600)
    answer: str = Field(min_length=1,max_length=300)
    distractors: list[str] = Field(min_length=3,max_length=3)

    @model_validator(mode='after')
    def distinct(self):
        values=[self.answer,*self.distractors]
        if any(not normalize(v) or len(v)>300 for v in values) or len({normalize(v) for v in values})!=4:
            raise ValueError('Need one answer and three distinct nonempty distractors')
        return self


def parse_minimal(raw):
    def pairs(items):
        result={}
        for key,value in items:
            if key in result: raise ValueError('Duplicate JSON key')
            result[key]=value
        return result
    value=json.loads(raw,object_pairs_hook=pairs,parse_constant=lambda v:(_ for _ in ()).throw(ValueError(v)))
    return None if value is None else MinimalQuestion.model_validate(value)


def expand_minimal(value,source_id,quote,seed=None):
    """Source quote is displayed as evidence, not invented explanatory reasoning."""
    if value is None: return None
    if not source_id or not quote.strip(): raise ValueError('Source snapshot required')
    options=[{'text':value.answer,'correct':True}]+[{'text':d.strip(),'correct':False} for d in value.distractors]
    random.Random(seed).shuffle(options)
    citations=[{'sourceId':source_id,'evidenceQuote':quote}]
    return {'type':'SINGLE_CHOICE','prompt':value.question,'options':options,'acceptedAnswers':[],
        'explanation':'Căn cứ trong tài liệu: '+quote,'questionCitations':citations,
        'answerCitations':citations,'explanationCitations':citations}
