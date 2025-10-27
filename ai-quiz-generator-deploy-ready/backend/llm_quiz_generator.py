import os, json
from backend.utils.logger import logger
try:
    from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
    TENACITY = True
except Exception:
    TENACITY = False

PROMPT_PATH = os.path.join(os.path.dirname(__file__), '..', 'langchain_prompts', 'quiz_prompt.txt')

def _load_prompt():
    try:
        return open(PROMPT_PATH).read()
    except:
        return "Generate between 5 and 10 multiple-choice questions from the article content: {{CONTENT}}"

def _fallback(title):
    logger.info('Using fallback generator for title: %s', title)
    quiz = []
    for i in range(5):
        quiz.append({
            'question': f'Sample question {i+1} about {title}',
            'options': ['Option A','Option B','Option C','Option D'],
            'answer': 'Option A',
            'difficulty': 'easy' if i<2 else 'medium',
            'explanation': 'Fallback generated explanation.'
        })
    related = ['Related topic A','Related topic B','Related topic C']
    return quiz, related

def _call_llm_once(title, text):
    provider = os.getenv('LLM_PROVIDER','').lower()
    prompt_template = _load_prompt().replace('{{TITLE}}', title).replace('{{CONTENT}}', text[:3800])
    if provider == 'gemini':
        # Attempt to call Gemini via LangChain if available
        try:
            from langchain import LLMChain, PromptTemplate
            from langchain.chat_models import GoogleGemini
            from langchain.output_parsers import PydanticOutputParser
        except Exception as e:
            logger.exception('LangChain/Gemini libs missing: %s', e)
            raise RuntimeError('LangChain/Gemini libs missing: ' + str(e))
        model = os.getenv('GEMINI_MODEL','gemini-1.5-pro')
        temp = float(os.getenv('GEMINI_TEMPERATURE','0.0'))
        # Use a simple prompt and expect JSON; in production, use PydanticOutputParser
        prompt = PromptTemplate(input_variables=['input'], template=prompt_template)
        llm = GoogleGemini(model=model, temperature=temp)
        chain = LLMChain(llm=llm, prompt=prompt)
        out = chain.run({'input': prompt_template})
        # Try to extract JSON from output
        try:
            parsed = json.loads(out)
            quiz = parsed.get('quiz', [])
            related = parsed.get('related_topics', [])
            return quiz, related
        except Exception as e:
            logger.exception('Failed to parse LLM output as JSON: %s', e)
            raise
    else:
        raise RuntimeError('No LLM provider configured')

def generate_with_llm(title, text):
    attempts = int(os.getenv('LLM_RETRY_ATTEMPTS','3'))
    delay = int(os.getenv('LLM_RETRY_DELAY','2'))
    use_retry = TENACITY and os.getenv('LLM_PROVIDER','').lower() == 'gemini'
    if use_retry:
        @retry(stop=stop_after_attempt(attempts), wait=wait_exponential(multiplier=delay, min=delay, max=30), retry=retry_if_exception_type(Exception))
        def call():
            logger.info('Attempting LLM call for %s', title)
            return _call_llm_once(title, text)
        try:
            return call()
        except Exception as e:
            logger.exception('All LLM attempts failed: %s', e)
            return _fallback(title)
    else:
        try:
            return _call_llm_once(title, text)
        except Exception as e:
            logger.exception('LLM call failed, fallback: %s', e)
            return _fallback(title)
