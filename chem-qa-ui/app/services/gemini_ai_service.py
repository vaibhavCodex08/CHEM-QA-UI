import os
import time
import json
import hashlib
import re
from datetime import datetime
from functools import wraps
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()
print(f"[ENV] GEMINI_API_KEY present: {bool(os.getenv('GEMINI_API_KEY'))}")


class RequestLimiter:
    def __init__(self):
        self.requests = {}
        self.cleanup_interval = 300
        self.last_cleanup = time.time()

    def is_duplicate_request(self, user_id, request_data, time_window=10):
        current_time = time.time()
        request_hash = hashlib.md5(str(request_data).encode()).hexdigest()
        if user_id not in self.requests:
            self.requests[user_id] = []
        user_requests = self.requests[user_id]
        for ts, h in user_requests:
            if current_time - ts < time_window and h == request_hash:
                return True
        user_requests.append((current_time, request_hash))
        self.requests[user_id] = [
            (ts, h) for ts, h in user_requests if current_time - ts < time_window
        ]
        return False

    def cleanup_old_requests(self):
        current_time = time.time()
        if current_time - self.last_cleanup > self.cleanup_interval:
            cutoff = current_time - 600
            for uid in list(self.requests):
                self.requests[uid] = [
                    (ts, h) for ts, h in self.requests[uid] if ts > cutoff
                ]
                if not self.requests[uid]:
                    del self.requests[uid]
            self.last_cleanup = current_time


request_limiter = RequestLimiter()


def advanced_rate_limit(max_per_minute=5, max_per_hour=30):
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            user_id = kwargs.get('user_id', 'anonymous')
            now = time.time()
            reqs = request_limiter.requests.get(user_id, [])
            if len([ts for ts, _ in reqs if ts > now - 60]) >= max_per_minute:
                raise Exception(f"Rate limit: {max_per_minute}/minute")
            if len([ts for ts, _ in reqs if ts > now - 3600]) >= max_per_hour:
                raise Exception(f"Rate limit: {max_per_hour}/hour")
            request_limiter.cleanup_old_requests()
            return fn(*args, **kwargs)
        return wrapper
    return decorator


class GeminiChemistryAI:
    def __init__(self):
        """Initialize the Gemini Chemistry AI service"""
        print("[INIT] Initializing GeminiChemistryAI...")
    
        self.api_key = os.getenv("GEMINI_API_KEY")
        self.usage_file = "gemini_usage.json"
    
        if not self.api_key:
          raise ValueError("GEMINI_API_KEY environment variable not set")
    
        print(f"[INIT] API Key length: {len(self.api_key)}")
    
        # Configure genai
        genai.configure(api_key=self.api_key)
    
         # Updated model names for 2025
        model_options = [
            "gemini-2.0-flash",           # Latest fast model ✅
            "gemini-flash-latest",         # Stable version ✅
            "gemini-2.5-flash",           # Newest 2.5 ✅
            "gemini-2.0-flash-001",       # Specific version
            "gemini-pro-latest"           # Pro fallback
        ]
    
        self.model = None
        self.model_name = None
    
        for model_name in model_options:
            try:
                print(f"[INIT] Trying model: {model_name}...")
                test_model = genai.GenerativeModel(model_name)
            
            # Quick connection test
                test_result = test_model.generate_content(
                     "test",
                     generation_config={'max_output_tokens': 5}
                )
            
                if test_result and hasattr(test_result, 'text'):
                     self.model = test_model
                     self.model_name = model_name
                     print(f"[INIT] ✅ Successfully initialized with: {model_name}")
                     break
                
            except Exception as e:
                 print(f"[INIT] ❌ Model {model_name} failed: {str(e)[:80]}")
                 continue
    
        if not self.model:
        # Don't fail - just use the first available model from the list
            print("[INIT] ⚠️ Fallback: Using first available model")
            try:
                self.model = genai.GenerativeModel("gemini-2.0-flash")
                self.model_name = "gemini-2.0-flash"
                print(f"[INIT] ✅ Fallback successful with: gemini-2.0-flash")
            except Exception as e:
                print(f"[INIT] ❌ Fallback failed: {str(e)}")
                raise ValueError("Failed to initialize any Gemini model. Please check your API key and internet connection.")


    def track_usage(self):
        now = datetime.now()
        today = now.date().isoformat()
        hour = str(now.hour)
        try:
            usage = json.load(open(self.usage_file)) if os.path.exists(self.usage_file) else {}
            usage.setdefault(today, {})
            usage[today].setdefault(hour, 0)
            usage[today][hour] += 1
            daily_total = sum(usage[today].values())
            with open(self.usage_file, 'w') as f:
                json.dump(usage, f)
            return {'hourly': usage[today][hour], 'daily': daily_total}
        except Exception:
            return {'hourly': 0, 'daily': 0}

    def clean_latex_formatting(self, text):
        """Remove LaTeX formatting and convert to plain text"""
        if not text:
            return text
        
        text = re.sub(r'\$([^$]*)\$', r'\1', text)
        text = re.sub(r'\\text\{([^}]*)\}', r'\1', text)
        text = re.sub(r'\\([a-zA-Z]+)\{([^}]*)\}', r'\2', text)
        text = text.replace('\\', '')
        text = re.sub(r'\{([^}]*)\}', r'\1', text)
        
        subscript_map = {
            '₀': '0', '₁': '1', '₂': '2', '₃': '3', '₄': '4',
            '₅': '5', '₆': '6', '₇': '7', '₈': '8', '₉': '9'
        }
        for sub, normal in subscript_map.items():
            text = text.replace(sub, normal)
        
        superscript_map = {
            '⁰': '0', '¹': '1', '²': '2', '³': '3', '⁴': '4',
            '⁵': '5', '⁶': '6', '⁷': '7', '⁸': '8', '⁹': '9',
            '⁺': '+', '⁻': '-'
        }
        for sup, normal in superscript_map.items():
            text = text.replace(sup, normal)
        
        return text

    def is_chemistry_related(self, question):
        """Check if question is chemistry-related"""
        keywords = [
            'atom', 'molecule', 'element', 'compound', 'reaction', 'bond', 'ionic', 'covalent',
            'periodic', 'electron', 'proton', 'neutron', 'chemical', 'formula', 'equation',
            'acid', 'base', 'ph', 'oxidation', 'reduction', 'catalyst', 'isomer', 'organic',
            'inorganic', 'stoichiometry', 'mole', 'molecular', 'atomic', 'valency', 'chemistry',
            'orbital', 'hybridization', 'resonance', 'polarity', 'solubility'
        ]
        
        q_lower = question.lower()
        found = [k for k in keywords if k in q_lower]
        
        if found:
            return True, f"Chemistry keywords: {', '.join(found[:2])}"
        
        non_chem = ['java', 'python', 'programming', 'history', 'sports', 'weather']
        found_non = [k for k in non_chem if k in q_lower]
        
        if found_non:
            return False, f"Non-chemistry: {', '.join(found_non[:2])}"
        
        return True, "Allowing question"

    def _generate_and_extract(self, prompt, config):
        """Safely extract text from Gemini API response"""
        try:
            result = self.model.generate_content(prompt, generation_config=config)
            
            if not result:
                return "<p>❌ API returned empty result</p>"
            
            if hasattr(result, 'text') and result.text:
                text = result.text.strip()
                if text:
                    text = self.clean_latex_formatting(text)
                    formatted = text.replace('\n\n', '</p><p>').replace('\n', '<br>')
                    return f'<p>{formatted}</p>'
            
            return "<p>❌ No content generated</p>"
            
        except Exception as e:
            error_msg = str(e)
            if "429" in error_msg or "quota" in error_msg.lower():
                return "<p>⏰ API quota exceeded. Please try again later.</p>"
            elif "403" in error_msg:
                return "<p>🔑 API key issue. Check your GEMINI_API_KEY.</p>"
            elif "404" in error_msg:
                return "<p>❌ Model not found. API configuration issue.</p>"
            return f"<p>❌ Error: {error_msg[:100]}</p>"

    @advanced_rate_limit(max_per_minute=3, max_per_hour=20)
    def ask_chemistry_question(self, question, context="", user_id='anonymous'):
        if request_limiter.is_duplicate_request(user_id, {'q': question}):
            return "<p>⏳ Please wait before asking again.</p>"
        
        is_chem, reason = self.is_chemistry_related(question)
        
        if not is_chem:
            return """<div class="alert alert-warning">
                <span>⚠️ This question is not related to chemistry. Please ask about chemistry topics.</span>
            </div>"""
        
        usage = self.track_usage()
        if usage['hourly'] > 15:
            return "<p>⏰ Hourly limit reached (15/hour). Try again later.</p>"
        if usage['daily'] > 100:
            return "<p>📊 Daily limit reached (100/day). Try again tomorrow.</p>"
        
        prompt = f"""As a chemistry tutor, answer this question: {question}

FORMATTING: Use ONLY plain text - no LaTeX, no special notation.
Write formulas like: H2O, CO2, NaCl
Structure: Main Concept, Key Points, Applications, Summary"""

        return self._generate_and_extract(prompt, {
            'temperature': 0.3,
            'max_output_tokens': 800,
            'top_p': 0.9,
            'top_k': 40
        })

    @advanced_rate_limit(max_per_minute=2, max_per_hour=15)
    def explain_element(self, element_data, user_id='anonymous'):
        if not element_data:
            return "<p>Element data not available.</p>"
        
        if request_limiter.is_duplicate_request(user_id, {'el': element_data.get('symbol')}):
            return f"<p>⏳ Please wait before asking about {element_data.get('symbol')} again.</p>"
        
        usage = self.track_usage()
        if usage['hourly'] > 10:
            return "<p>⏰ Hourly limit reached. Try again later.</p>"
        
        element_info = f"""Element: {element_data.get('name', 'Unknown')} ({element_data.get('symbol', 'X')})
Atomic Number: {element_data.get('number', 'N/A')}
Atomic Mass: {element_data.get('atomic_mass', 'N/A')}
Category: {element_data.get('category', 'N/A')}"""

        prompt = f"""Explain {element_data.get('name')} using this data:

{element_info}

FORMATTING: Plain text only
Include: Properties, Uses, Interesting Facts, Safety"""

        return self._generate_and_extract(prompt, {
            'temperature': 0.6,
            'max_output_tokens': 800
        })

    @advanced_rate_limit(max_per_minute=2, max_per_hour=15)
    def explain_reaction(self, reaction_data, user_id='anonymous'):
        if not reaction_data:
            return "<p>Reaction data not available.</p>"
        
        if request_limiter.is_duplicate_request(user_id, {'rxn': reaction_data.get('equation')}):
            return "<p>⏳ Please wait before asking about the same reaction again.</p>"
        
        usage = self.track_usage()
        if usage['hourly'] > 10:
            return "<p>⏰ Hourly limit reached. Try again later.</p>"
        
        reaction_info = f"""Equation: {reaction_data.get('equation', 'No equation')}
Category: {reaction_data.get('category', 'Unknown')}
Type: {reaction_data.get('type', 'Unknown')}"""

        prompt = f"""Explain this reaction:

{reaction_info}

FORMATTING: Plain text only
Include: Overview, Mechanism, Conditions, Applications"""

        return self._generate_and_extract(prompt, {
            'temperature': 0.6,
            'max_output_tokens': 800
        })

    @advanced_rate_limit(max_per_minute=2, max_per_hour=15)
    def solve_problem(self, problem, user_id='anonymous'):
        if request_limiter.is_duplicate_request(user_id, {'prob': problem[:100]}):
            return "<p>⏳ Please wait before submitting again.</p>"
        
        is_chem, _ = self.is_chemistry_related(problem)
        
        if not is_chem:
            return """<div class="alert alert-error">
                <span>🚫 This is not a chemistry problem.</span>
            </div>"""
        
        usage = self.track_usage()
        if usage['hourly'] > 10:
            return "<p>⏰ Hourly limit reached. Try again later.</p>"
        
        prompt = f"""Solve this chemistry problem step-by-step:

{problem}

FORMATTING: Plain text only. Write formulas like NaCl, H2SO4
Structure: Given, Required, Formula, Steps, Final Answer"""

        return self._generate_and_extract(prompt, {
            'temperature': 0.5,
            'max_output_tokens': 1200
        })


# Global instance - MUST be at the end
gemini_ai = GeminiChemistryAI()
