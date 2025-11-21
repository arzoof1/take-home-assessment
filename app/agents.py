import re
import random
import hashlib
from typing import List, Tuple
from collections import Counter
from app.models import SERPResult, SERPAnalysis, ArticleOutline, OutlineSection, GeneratedArticle, SEOMetadata, LinkingSuggestions, InternalLink, ExternalLink, QualityScore, FAQSection, FAQItem
from app.utils import llm, text_processor
from app.config import settings

class SERPAnalyzer:
    def analyze(self, topic: str, results: List[SERPResult]) -> SERPAnalysis:
        avg_title_length = sum(len(r.title) for r in results) // len(results) if results else 0
        primary_keywords = self._extract_primary_keywords(results, topic)
        secondary_keywords = self._extract_secondary_keywords(results)
        common_topics = self._extract_common_topics(results)
        search_intent = self._determine_intent(results)
        return SERPAnalysis(results=results, primary_keywords=primary_keywords, secondary_keywords=secondary_keywords, common_topics=common_topics, search_intent=search_intent, avg_title_length=avg_title_length)
    
    def _extract_primary_keywords(self, results: List[SERPResult], topic: str) -> List[str]:
        all_text = " ".join([f"{r.title} {r.snippet}" for r in results])
        words = text_processor.tokenize(all_text.lower())
        phrases = []
        for i in range(len(words) - 1):
            phrase = f"{words[i]} {words[i+1]}"
            if text_processor.is_meaningful_phrase(phrase):
                phrases.append(phrase)
        for i in range(len(words) - 2):
            phrase = f"{words[i]} {words[i+1]} {words[i+2]}"
            if text_processor.is_meaningful_phrase(phrase):
                phrases.append(phrase)
        phrase_counts = Counter(phrases)
        top_phrases = [p for p, c in phrase_counts.most_common(10) if c >= 2]
        if topic.lower() not in top_phrases:
            top_phrases.insert(0, topic.lower())
        return top_phrases[:5]
    
    def _extract_secondary_keywords(self, results: List[SERPResult]) -> List[str]:
        all_text = " ".join([f"{r.title} {r.snippet}" for r in results])
        words = text_processor.tokenize(all_text.lower())
        word_counts = Counter([w for w in words if text_processor.is_meaningful_word(w)])
        return [w for w, c in word_counts.most_common(20) if c >= 3][:10]
    
    def _extract_common_topics(self, results: List[SERPResult]) -> List[str]:
        titles_text = "\n".join([f"{i+1}. {r.title}" for i, r in enumerate(results)])
        prompt = f"Analyze these search result titles and identify 5-7 common topics/themes:\n\n{titles_text}\n\nRespond with JSON: {{\"topics\": [\"topic 1\", \"topic 2\", ...]}}"
        try:
            response = llm.generate_json(prompt, "You are an SEO analyst expert at identifying content themes.")
            return response.get("topics", [])
        except:
            return self._fallback_topics(results)
    
    def _determine_intent(self, results: List[SERPResult]) -> str:
        title_text = " ".join([r.title for r in results]).lower()
        if any(w in title_text for w in ["how to", "guide", "tutorial", "learn"]):
            return "informational"
        elif any(w in title_text for w in ["buy", "price", "cost", "review", "best", "top"]):
            return "commercial"
        return "informational"
    
    def _fallback_topics(self, results: List[SERPResult]) -> List[str]:
        topics = []
        for r in results:
            for word in r.title.split():
                if word[0].isupper() and word.lower() not in ['the', 'a', 'an', 'in', 'for']:
                    topics.append(word)
        return [t for t, _ in Counter(topics).most_common(7)]

class OutlineGenerator:
    def _get_variation_seed(self, topic: str, job_id: str = None, timestamp: float = None) -> int:
        import time
        seed_str = topic
        if job_id:
            seed_str += job_id
        if timestamp is None:
            timestamp = time.time()
        seed_str += str(int(timestamp * 1000) % 100000)
        seed_hash = hashlib.md5(seed_str.encode()).hexdigest()[:8]
        return int(seed_hash, 16) % 10000
    
    def _get_writing_style(self, seed: int) -> str:
        styles = [
            "authoritative and data-driven",
            "conversational and approachable",
            "practical and action-oriented",
            "comprehensive and in-depth",
            "concise and focused",
            "storytelling and engaging",
            "analytical and research-based"
        ]
        return styles[seed % len(styles)]
    
    def _get_structure_approach(self, seed: int) -> str:
        approaches = [
            "problem-solution framework",
            "chronological progression",
            "importance-based ranking",
            "category-based organization",
            "pros and cons analysis",
            "step-by-step tutorial",
            "comparison and evaluation"
        ]
        return approaches[seed % len(approaches)]
    
    def generate(self, topic: str, serp_analysis: SERPAnalysis, target_word_count: int, job_id: str = None) -> ArticleOutline:
        import time
        seed = self._get_variation_seed(topic, job_id, time.time())
        random.seed(seed)
        writing_style = self._get_writing_style(seed)
        structure_approach = self._get_structure_approach(seed)
        primary_kw = ", ".join(serp_analysis.primary_keywords[:5])
        topics_str = "\n".join([f"- {t}" for t in serp_analysis.common_topics])
        section_count = random.randint(5, 8)
        prompt = f"""Create a unique, detailed article outline for: {topic}
Target Word Count: {target_word_count}
Search Intent: {serp_analysis.search_intent}
Writing Style: {writing_style}
Structure Approach: {structure_approach}
Key Topics: {topics_str}
Primary Keywords: {primary_kw}

Create outline with:
- ONE unique H1 title (be creative, avoid generic titles)
- {section_count} H2 sections using {structure_approach}
- Each H2 should have 2-4 H3 subsections
- Vary section titles - use different phrasings and angles
- Make each section title unique and engaging

Respond with JSON:
{{
    "title": "Unique H1 title",
    "introduction_points": ["point 1", "point 2", "point 3"],
    "sections": [{{"level": 2, "title": "Unique H2", "topics_to_cover": ["topic 1"], "target_word_count": 200}}],
    "conclusion_points": ["takeaway 1"],
    "estimated_word_count": {target_word_count}
}}"""
        try:
            temp = 0.7 + (seed % 10) * 0.02
            response = llm.generate_json(prompt, f"You are an expert SEO content strategist. Create unique, {writing_style} outlines.", temp=temp)
            sections = [OutlineSection(level=s["level"], title=s["title"], topics_to_cover=s["topics_to_cover"], target_word_count=s["target_word_count"]) for s in response.get("sections", [])]
            return ArticleOutline(title=response.get("title", "Untitled"), introduction_points=response.get("introduction_points", []), sections=sections, conclusion_points=response.get("conclusion_points", []), estimated_word_count=response.get("estimated_word_count", target_word_count))
        except:
            return self._fallback_outline(topic, serp_analysis, target_word_count)
    
    def _fallback_outline(self, topic: str, serp_analysis: SERPAnalysis, target_word_count: int) -> ArticleOutline:
        topics = serp_analysis.common_topics[:6]
        words_per_section = (target_word_count - 400) // len(topics) if topics else 200
        sections = [OutlineSection(level=2, title=t, topics_to_cover=[f"Key aspects of {t}", "Benefits and use cases"], target_word_count=words_per_section) for t in topics]
        return ArticleOutline(title=f"Complete Guide to {topic.title()}", introduction_points=[f"Overview of {topic}", "Why this matters", "What you'll learn"], sections=sections, conclusion_points=["Summary of key points", f"Best practices for {topic}", "Next steps"], estimated_word_count=target_word_count)

class ContentWriter:
    def _get_variation_seed(self, topic: str, job_id: str = None, timestamp: float = None) -> int:
        import time
        seed_str = topic
        if job_id:
            seed_str += job_id
        if timestamp is None:
            timestamp = time.time()
        seed_str += str(int(timestamp * 1000) % 100000)
        seed_hash = hashlib.md5(seed_str.encode()).hexdigest()[:8]
        return int(seed_hash, 16) % 10000
    
    def _get_writing_techniques(self, seed: int) -> List[str]:
        techniques = [
            "Start each section with a compelling statistic or fact",
            "Include real-world examples and case studies throughout",
            "Use actionable tips and step-by-step instructions",
            "Incorporate expert quotes and industry insights",
            "Add troubleshooting sections for common problems",
            "Include comparison tables and visual descriptions",
            "Use metaphors and analogies to explain complex concepts",
            "Vary sentence structure and paragraph length",
            "Include specific numbers, data points, and metrics",
            "Tell brief stories or anecdotes where relevant"
        ]
        selected = random.sample(techniques, k=min(4, len(techniques)))
        random.seed(seed)
        return selected
    
    def _get_tone_variation(self, seed: int) -> str:
        tones = [
            "professional yet approachable",
            "conversational and friendly",
            "authoritative and expert",
            "practical and straightforward",
            "engaging and storytelling",
            "analytical and data-focused"
        ]
        return tones[seed % len(tones)]
    
    def write(self, topic: str, outline: ArticleOutline, serp_analysis: SERPAnalysis, target_word_count: int, job_id: str = None) -> GeneratedArticle:
        primary_keyword = serp_analysis.primary_keywords[0] if serp_analysis.primary_keywords else topic
        content = self._generate_content_with_retry(outline, primary_keyword, serp_analysis, target_word_count, topic, job_id)
        word_count = text_processor.count_words(content)
        seo_metadata = self._generate_seo_metadata(outline.title, content, primary_keyword, serp_analysis.secondary_keywords)
        return GeneratedArticle(title=outline.title, content=content, word_count=word_count, seo_metadata=seo_metadata.dict(), outline=outline.dict(), linking_suggestions={}, quality_score=None, faq_section=None)
    
    def _generate_content_with_retry(self, outline: ArticleOutline, primary_keyword: str, serp_analysis: SERPAnalysis, target_word_count: int, topic: str, job_id: str = None, max_retries: int = 5) -> str:
        tolerance = max(50, int(target_word_count * 0.03))
        content = None
        for attempt in range(max_retries):
            try:
                content = self._generate_content(outline, primary_keyword, serp_analysis, target_word_count, topic, attempt, job_id)
                word_count = text_processor.count_words(content)
                
                if word_count < 100:
                    print(f"Warning: Generated content only {word_count} words on attempt {attempt + 1}. Retrying...")
                    if attempt < max_retries - 1:
                        continue
                    else:
                        content = self._expand_content(content, outline, primary_keyword, target_word_count, word_count)
                        word_count = text_processor.count_words(content)
                
                diff = word_count - target_word_count
                if abs(diff) <= tolerance:
                    print(f"Content word count acceptable: {word_count} (target: {target_word_count}, diff: {diff})")
                    return content
                
                if word_count < target_word_count - tolerance:
                    words_needed = target_word_count - word_count
                    print(f"Content is {word_count} words, need {words_needed} more. Expanding...")
                    content = self._expand_content(content, outline, primary_keyword, target_word_count, word_count)
                    word_count = text_processor.count_words(content)
                    if abs(word_count - target_word_count) <= tolerance:
                        return content
                elif word_count > target_word_count + tolerance:
                    excess = word_count - target_word_count
                    print(f"Content is {word_count} words, {excess} words too long. Trimming...")
                    content = self._trim_content(content, target_word_count, word_count)
                    word_count = text_processor.count_words(content)
                    if abs(word_count - target_word_count) <= tolerance:
                        return content
                    if attempt < max_retries - 1 and word_count > target_word_count * 1.2:
                        print(f"Still too long ({word_count} words). Retrying...")
                        continue
            except Exception as e:
                print(f"Error on attempt {attempt + 1}: {e}")
                if attempt < max_retries - 1:
                    continue
                raise
        
        if content is None:
            raise Exception("Failed to generate content after all retries")
        
        final_word_count = text_processor.count_words(content)
        if final_word_count > target_word_count * 1.2:
            print(f"Warning: Final content is {final_word_count} words, {final_word_count - target_word_count} over target. Trimming...")
            content = self._trim_content(content, target_word_count, final_word_count)
        elif final_word_count < target_word_count * 0.8:
            print(f"Warning: Final content only {final_word_count} words. Forcing expansion...")
            content = self._expand_content(content, outline, primary_keyword, target_word_count, final_word_count)
        
        return content
    
    def _generate_content(self, outline: ArticleOutline, primary_keyword: str, serp_analysis: SERPAnalysis, target_word_count: int, topic: str, attempt: int = 0, job_id: str = None) -> str:
        import time
        seed = self._get_variation_seed(topic, job_id, time.time() + attempt * 1000)
        random.seed(seed + attempt)
        techniques = self._get_writing_techniques(seed)
        tone = self._get_tone_variation(seed)
        sections_text = "\n".join([f"{'##' if s.level == 2 else '###'} {s.title}\nTopics: {', '.join(s.topics_to_cover)}\nTarget: {s.target_word_count} words" for s in outline.sections])
        secondary_kw = ", ".join(serp_analysis.secondary_keywords[:8])
        techniques_str = "\n".join([f"- {t}" for t in techniques])
        temp = 0.7 + (seed % 15) * 0.01
        min_words = int(target_word_count * 0.97)
        max_words = int(target_word_count * 1.03)
        sentence_starters = [
            "In today's", "When it comes to", "One of the most", "It's important to", "Many people",
            "Research shows", "According to", "Studies indicate", "Experts suggest", "The key to",
            "Understanding", "To effectively", "While some", "For those", "Whether you're",
            "The reality is", "What makes", "Consider this", "Imagine if", "The truth about",
            "Let's explore", "Here's why", "This means", "The fact is", "It's worth noting"
        ]
        selected_starters = random.sample(sentence_starters, k=min(8, len(sentence_starters)))
        starters_str = ", ".join(selected_starters)
        
        serp_context = "\n".join([f"{r.rank}. {r.title}: {r.snippet}" for r in serp_analysis.results[:10]])
        common_topics_str = ", ".join(serp_analysis.common_topics[:7])
        
        prompt = f"""Write a complete, unique, publish-ready SEO-optimized article based on the top Google search results. Reformulate and synthesize the information from these top results into a comprehensive, original article.

TOP GOOGLE SEARCH RESULTS (use these as reference, but write original content):
{serp_context}

COMMON TOPICS TO COVER: {common_topics_str}

TITLE: {outline.title}
PRIMARY KEYWORD: {primary_keyword}
SECONDARY KEYWORDS: {secondary_kw}
CRITICAL WORD COUNT REQUIREMENT: The article MUST be EXACTLY {target_word_count} words. Acceptable range: {min_words}-{max_words} words. Count words carefully and ensure you reach this target.
WRITING TONE: {tone}

INTRODUCTION (~{int(target_word_count * 0.10)} words):
{chr(10).join(['- ' + p for p in outline.introduction_points])}

SECTIONS:
{sections_text}

CONCLUSION (~{int(target_word_count * 0.08)} words):
{chr(10).join(['- ' + p for p in outline.conclusion_points])}

WRITING TECHNIQUES TO USE:
{techniques_str}

VARY YOUR SENTENCE STARTERS - Use these and other varied openings:
{starters_str}

CRITICAL REQUIREMENTS (in order of importance):
1. CRITICAL - WORD COUNT: The article MUST be exactly {target_word_count} words (acceptable: {min_words}-{max_words}). This is the most important requirement. Count words as you write and ensure you reach this target.
2. CRITICAL - FULL PARAGRAPHS: Write complete paragraphs with actual content under each heading. Do NOT just write headings. Each section must have substantial paragraph content (at least 3-5 sentences per section).
3. CRITICAL - UNIQUENESS: Make this article COMPLETELY UNIQUE. Vary sentence starters, avoid repetitive phrases, use different examples, and create fresh content. Do NOT use the same opening words or phrases repeatedly.
4. CRITICAL - USE SERP DATA: Synthesize information from the top Google results above. Reformulate the content in your own words - do NOT copy. Extract key insights, facts, and information, then write original content.
5. Use "{primary_keyword}" naturally in first 100 words, 2-3 headers, throughout (1-2% density)
6. Incorporate secondary keywords naturally and vary their placement
7. Write in a {tone} tone - sound human, not robotic or AI-generated
8. Use Markdown: # for H1, ## for H2, ### for H3, **bold** for emphasis
9. Vary paragraph length (mix short 1-2 sentence paragraphs with longer 3-4 sentence ones)
10. Use different sentence structures - mix simple, compound, and complex sentences. Vary sentence length.
11. Include specific examples, numbers, and concrete details from the search results
12. Make each section unique - vary your approach, don't repeat the same structure or patterns
13. Write as if you're a human expert sharing knowledge, not a content generator
14. If you're short on words, expand sections with more detail, examples, case studies, statistics, and explanations
15. AVOID REPETITION: Do not start multiple sentences with the same words. Vary your language throughout.

IMPORTANT: 
- Write FULL PARAGRAPHS under each heading, not just headings
- VARY your sentence starters - don't use "The", "This", "It" repeatedly
- Synthesize information from the search results - reformulate in your own words
- Before finishing, count the words. If you have fewer than {target_word_count} words, add more paragraph content. If you have more than {target_word_count} words, trim unnecessary parts.
- The final word count must be {target_word_count} words
- Most of the word count should come from paragraph content, not headings
- Make this article UNIQUE and DIFFERENT from any other article on this topic

Write the complete article now. Make it unique, engaging, valuable, varied, and EXACTLY {target_word_count} words."""
        try:
            system_msg = f"You are an expert content writer creating unique, high-quality, SEO-optimized articles. Write in a {tone} tone that sounds completely human-written. You MUST write exactly {target_word_count} words - this is critical. Do NOT exceed {max_words} words."
            max_tokens = min(int(target_word_count * 4), 8192)
            max_tokens = max(max_tokens, 1000)
            content = llm.generate(prompt, system_msg, temp=temp, max_tok=max_tokens).strip()
            word_count = text_processor.count_words(content)
            if word_count < 100:
                raise Exception(f"Generated content too short: {word_count} words")
            if word_count > target_word_count * 2:
                raise Exception(f"Generated content too long: {word_count} words (target: {target_word_count})")
            return content
        except Exception as e:
            print(f"Warning: LLM generation failed: {e}. Attempting fallback with LLM using SERP data...")
            return self._fallback_content_with_llm(outline, primary_keyword, target_word_count, topic, serp_analysis)
    
    def _expand_content(self, content: str, outline: ArticleOutline, primary_keyword: str, target_word_count: int, current_word_count: int) -> str:
        words_needed = target_word_count - current_word_count
        if words_needed <= 0:
            return content
        if words_needed > target_word_count:
            words_needed = int(target_word_count * 0.5)
        min_target = int(target_word_count * 0.97)
        max_target = int(target_word_count * 1.03)
        expansion_prompt = f"""The following article is {current_word_count} words, but needs to be exactly {target_word_count} words. You need to add approximately {words_needed} more words.

CRITICAL: The expanded article must be between {min_target} and {max_target} words (target: {target_word_count} words). Do NOT exceed {max_target} words.

Instructions:
1. Keep ALL existing content - do not remove or shorten anything
2. Add more detail, examples, case studies, statistics, or explanations to existing sections
3. Expand paragraphs naturally with additional insights
4. Add specific numbers, data points, or real-world examples
5. Maintain the same writing style and tone
6. Do NOT change the structure, headings, or organization
7. Count words carefully - the final article must be {target_word_count} words, NOT more

Current article ({current_word_count} words):
{content[:2000]}

Expanded article (must be exactly {target_word_count} words, between {min_target} and {max_target}):"""
        try:
            max_tokens = min(int(words_needed * 4), 4000)
            max_tokens = max(max_tokens, 1000)
            expanded = llm.generate(expansion_prompt, f"You are an expert content writer. Expand articles naturally while maintaining quality. The article must be exactly {target_word_count} words, not more.", temp=0.7, max_tok=max_tokens)
            expanded_word_count = text_processor.count_words(expanded)
            if expanded_word_count > max_target:
                return self._trim_content(expanded, target_word_count, expanded_word_count)
            return expanded.strip()
        except Exception as e:
            print(f"    Expansion failed: {e}")
            return content
    
    def _trim_content(self, content: str, target_word_count: int, current_word_count: int) -> str:
        if current_word_count <= target_word_count:
            return content
        words_to_remove = current_word_count - target_word_count
        min_target = int(target_word_count * 0.97)
        max_target = int(target_word_count * 1.03)
        
        lines = content.split('\n')
        non_heading_lines = [line for line in lines if not line.strip().startswith('#')]
        heading_lines = [line for line in lines if line.strip().startswith('#')]
        
        if len(non_heading_lines) == 0:
            return self._trim_content_via_llm(content, target_word_count, current_word_count)
        
        if current_word_count > target_word_count * 2:
            non_heading_text = '\n'.join(non_heading_lines)
            non_heading_word_count = text_processor.count_words(non_heading_text)
            if non_heading_word_count > target_word_count * 0.8:
                paragraphs = non_heading_text.split('\n\n')
                target_paragraphs = int(len(paragraphs) * (target_word_count / current_word_count))
                trimmed_paragraphs = paragraphs[:max(1, target_paragraphs)]
                trimmed_text = '\n\n'.join(trimmed_paragraphs)
                trimmed_count = text_processor.count_words(trimmed_text)
                if trimmed_count >= min_target:
                    result = self._reconstruct_with_headings(heading_lines, trimmed_text)
                    return result
        
        return self._trim_content_via_llm(content, target_word_count, current_word_count)
    
    def _reconstruct_with_headings(self, heading_lines: list, content_text: str) -> str:
        result = []
        content_paragraphs = content_text.split('\n\n')
        para_idx = 0
        for heading in heading_lines:
            result.append(heading)
            if para_idx < len(content_paragraphs):
                result.append('')
                result.append(content_paragraphs[para_idx])
                result.append('')
                para_idx += 1
        while para_idx < len(content_paragraphs):
            result.append('')
            result.append(content_paragraphs[para_idx])
            para_idx += 1
        return '\n'.join(result)
    
    def _trim_content_via_llm(self, content: str, target_word_count: int, current_word_count: int) -> str:
        min_target = int(target_word_count * 0.97)
        max_target = int(target_word_count * 1.03)
        words_to_remove = current_word_count - target_word_count
        trim_prompt = f"""The following article is {current_word_count} words, but needs to be exactly {target_word_count} words. You need to remove approximately {words_to_remove} words.

CRITICAL: The trimmed article must be between {min_target} and {max_target} words (target: {target_word_count} words).

Instructions:
1. Keep the most important and valuable content
2. Remove redundant sentences and repetitive information
3. Condense verbose paragraphs while maintaining meaning
4. Keep all headings and structure
5. Maintain the same writing style and tone
6. Do NOT remove key examples or important details
7. Do NOT remove paragraph content - keep substantial paragraphs under each heading
8. Preserve the balance between headings and paragraph content
9. Count words carefully - the final article must be {target_word_count} words
10. Most words should come from paragraph content, not headings

Current article ({current_word_count} words):
{content[:3000]}

Trimmed article (must be exactly {target_word_count} words, between {min_target} and {max_target}):"""
        try:
            max_tokens = min(int(target_word_count * 3), 4000)
            max_tokens = max(max_tokens, 1000)
            trimmed = llm.generate(trim_prompt, f"You are an expert content writer. Trim articles while maintaining quality and key information. The article must be exactly {target_word_count} words.", temp=0.7, max_tok=max_tokens)
            trimmed_count = text_processor.count_words(trimmed)
            if trimmed_count > max_target:
                paragraphs = trimmed.split('\n\n')
                target_paragraphs = int(len(paragraphs) * (target_word_count / trimmed_count))
                return '\n\n'.join(paragraphs[:max(1, target_paragraphs)])
            return trimmed.strip()
        except Exception as e:
            print(f"    Trimming via LLM failed: {e}, using smart truncation")
            return self._smart_truncate(content, target_word_count)
    
    def _smart_truncate(self, content: str, target_word_count: int) -> str:
        lines = content.split('\n')
        result = []
        word_count = 0
        for line in lines:
            line_words = text_processor.count_words(line)
            if word_count + line_words <= target_word_count:
                result.append(line)
                word_count += line_words
            elif line.strip().startswith('#'):
                result.append(line)
            else:
                remaining = target_word_count - word_count
                if remaining > 20:
                    words = line.split()
                    partial = ' '.join(words[:remaining])
                    result.append(partial)
                break
        return '\n'.join(result)
    
    def _generate_seo_metadata(self, title: str, content: str, primary_keyword: str, secondary_keywords: list) -> SEOMetadata:
        title_tag = title[:60] if len(title) <= 60 else title[:57] + "..."
        seed = self._get_variation_seed(primary_keyword)
        random.seed(seed)
        variations = [
            f"Create a unique, compelling meta description (150-160 chars) for: {title}\nPrimary Keyword: {primary_keyword}\nMake it stand out from generic descriptions.",
            f"Write an engaging meta description (150-160 chars) for: {title}\nPrimary Keyword: {primary_keyword}\nFocus on benefits and value proposition.",
            f"Generate a click-worthy meta description (150-160 chars) for: {title}\nPrimary Keyword: {primary_keyword}\nInclude a call to action naturally."
        ]
        prompt = random.choice(variations)
        try:
            temp = 0.7 + (seed % 5) * 0.02
            meta_desc = llm.generate(prompt, "You are an SEO expert creating unique meta descriptions.", temp=temp, max_tok=100).strip()
            if len(meta_desc) < 150:
                meta_desc = meta_desc + " Learn more about " + primary_keyword + "."
            if len(meta_desc) > 160:
                meta_desc = meta_desc[:157] + "..."
        except:
            meta_desc = f"Comprehensive guide to {primary_keyword}. Learn everything you need to know with expert insights and practical tips."[:160]
        word_count = text_processor.count_words(content)
        keyword_count = content.lower().count(primary_keyword.lower())
        keyword_density = keyword_count / word_count if word_count > 0 else 0
        content_lower = content.lower()
        used_secondary = [kw for kw in secondary_keywords[:15] if kw.lower() in content_lower][:10]
        return SEOMetadata(title_tag=title_tag, meta_description=meta_desc, primary_keyword=primary_keyword, secondary_keywords=used_secondary, keyword_density=keyword_density)
    
    def _fallback_content_with_llm(self, outline: ArticleOutline, primary_keyword: str, target_word_count: int, topic: str, serp_analysis: SERPAnalysis = None) -> str:
        sections_text = "\n".join([f"## {s.title}\nTopics: {', '.join(s.topics_to_cover)}\nTarget: {s.target_word_count} words" for s in outline.sections])
        serp_context = ""
        if serp_analysis and serp_analysis.results:
            serp_context = "\n\nTOP GOOGLE SEARCH RESULTS (use these as reference, but write original content):\n" + "\n".join([f"{r.rank}. {r.title}: {r.snippet}" for r in serp_analysis.results[:10]])
        
        fallback_prompt = f"""Write a complete SEO-optimized article with exactly {target_word_count} words based on the top Google search results. Reformulate the information into original, comprehensive content.

TITLE: {outline.title}
PRIMARY KEYWORD: {primary_keyword}
{serp_context}

SECTIONS TO COVER:
{sections_text}

CRITICAL: 
- The article MUST be exactly {target_word_count} words
- Write full paragraphs with actual content under each heading
- Synthesize information from search results - reformulate in your own words
- Use Markdown format: # for H1, ## for H2, ### for H3
- Make it unique, engaging, and valuable
- Avoid repetitive phrases or generic content

Write the complete article now."""
        try:
            content = llm.generate(fallback_prompt, "You are an expert content writer. Write complete, detailed articles based on search results. Reformulate information into original content.", temp=0.8, max_tok=int(target_word_count * 8))
            word_count = text_processor.count_words(content)
            if word_count < target_word_count * 0.5:
                print(f"Warning: Fallback content too short ({word_count} words), using expanded fallback")
                return self._fallback_content_expanded(outline, primary_keyword, target_word_count, serp_analysis)
            return content.strip()
        except Exception as e:
            print(f"Warning: Fallback LLM also failed: {e}")
            return self._fallback_content_expanded(outline, primary_keyword, target_word_count, serp_analysis)
    
    def _fallback_content_expanded(self, outline: ArticleOutline, primary_keyword: str, target_word_count: int, serp_analysis: SERPAnalysis = None) -> str:
        sections_text = "\n".join([f"## {s.title}\nTopics: {', '.join(s.topics_to_cover)}\nTarget: {s.target_word_count} words" for s in outline.sections])
        serp_context = ""
        if serp_analysis and serp_analysis.results:
            serp_context = "\n\nTOP GOOGLE SEARCH RESULTS (synthesize this information into original content):\n" + "\n".join([f"{r.rank}. {r.title}: {r.snippet}" for r in serp_analysis.results[:10]])
        
        final_fallback_prompt = f"""Write a complete, original SEO-optimized article with exactly {target_word_count} words. This is critical - the article must be exactly {target_word_count} words.

TITLE: {outline.title}
PRIMARY KEYWORD: {primary_keyword}
{serp_context}

INTRODUCTION POINTS:
{chr(10).join(['- ' + p for p in outline.introduction_points])}

SECTIONS:
{sections_text}

CONCLUSION POINTS:
{chr(10).join(['- ' + p for p in outline.conclusion_points])}

CRITICAL REQUIREMENTS:
1. The article MUST be exactly {target_word_count} words - count carefully
2. Write full, detailed paragraphs under each heading - NOT just headings
3. Synthesize information from search results - reformulate in your own words, do NOT copy
4. Use Markdown: # for H1, ## for H2, ### for H3
5. Make it unique, engaging, and valuable
6. Avoid repetitive phrases - vary your language
7. Include specific details, examples, and insights
8. Write as a human expert, not a template

Write the complete article now with exactly {target_word_count} words."""
        try:
            content = llm.generate(final_fallback_prompt, "You are an expert content writer. Write complete, original articles based on search results. The article must be exactly the specified word count.", temp=0.8, max_tok=int(target_word_count * 8))
            word_count = text_processor.count_words(content)
            if word_count < target_word_count * 0.7:
                print(f"Warning: Final fallback content still too short ({word_count} words)")
            return content.strip()
        except Exception as e:
            print(f"Error: All content generation methods failed: {e}")
            raise Exception(f"Failed to generate content after all attempts: {e}")

class LinkingStrategist:
    def generate_suggestions(self, article: GeneratedArticle, topic: str, serp_analysis: SERPAnalysis) -> LinkingSuggestions:
        return LinkingSuggestions(internal_links=self._generate_internal(article, topic, serp_analysis), external_links=self._generate_external(article, topic, serp_analysis))
    
    def _generate_internal(self, article: GeneratedArticle, topic: str, serp_analysis: SERPAnalysis) -> List[InternalLink]:
        content_preview = article.content[:2000]
        keywords_str = ", ".join(serp_analysis.primary_keywords[:3] + serp_analysis.secondary_keywords[:5])
        prompt = f"""Suggest 3-5 internal linking opportunities for article about "{topic}".

Article Preview: {content_preview}...
Related Keywords: {keywords_str}

Respond with JSON:
{{
    "internal_links": [
        {{"anchor_text": "text", "target_page": "/path", "context": "where/why"}}
    ]
}}"""
        try:
            response = llm.generate_json(prompt, "You are an SEO expert specializing in internal linking.")
            links = [InternalLink(anchor_text=l["anchor_text"], target_page=l["target_page"], context=l["context"]) for l in response.get("internal_links", [])[:5]]
            if len(links) < 3:
                links.extend(self._fallback_internal(topic, serp_analysis))
            return links[:5]
        except:
            return self._fallback_internal(topic, serp_analysis)
    
    def _generate_external(self, article: GeneratedArticle, topic: str, serp_analysis: SERPAnalysis) -> List[ExternalLink]:
        content_preview = article.content[:2000]
        prompt = f"""Suggest 2-4 authoritative external sources to cite for article about "{topic}".

Article Preview: {content_preview}...
Search Intent: {serp_analysis.search_intent}

Respond with JSON:
{{
    "external_links": [
        {{"url": "https://...", "source_name": "Name", "context": "where/why", "authority_type": "type"}}
    ]
}}"""
        try:
            response = llm.generate_json(prompt, "You are an SEO expert identifying authoritative sources.")
            links = [ExternalLink(url=l["url"], source_name=l["source_name"], context=l["context"], authority_type=l["authority_type"]) for l in response.get("external_links", [])[:4]]
            if len(links) < 2:
                links.extend(self._fallback_external())
            return links[:4]
        except:
            return self._fallback_external()
    
    def _fallback_internal(self, topic: str, serp_analysis: SERPAnalysis) -> List[InternalLink]:
        return [InternalLink(anchor_text=kw, target_page=f"/guides/{kw.replace(' ', '-')}", context=f"Link to related resource about {kw}") for kw in serp_analysis.secondary_keywords[:3]]
    
    def _fallback_external(self) -> List[ExternalLink]:
        return [ExternalLink(url="https://www.searchenginejournal.com/seo-guide/", source_name="Search Engine Journal", context="Cite SEO best practices", authority_type="industry publication"), ExternalLink(url="https://moz.com/beginners-guide-to-seo", source_name="Moz", context="Reference SEO principles", authority_type="industry authority")]

class QualityValidator:
    def validate(self, article: GeneratedArticle, primary_keyword: str) -> QualityScore:
        issues, suggestions = [], []
        word_count_score, wc_issues, wc_suggestions = self._check_word_count(article)
        keyword_score, kw_issues, kw_suggestions = self._check_keyword(article, primary_keyword)
        structure_score, struct_issues, struct_suggestions = self._check_structure(article)
        readability_score, read_issues, read_suggestions = self._check_readability(article)
        issues.extend(wc_issues + kw_issues + struct_issues + read_issues)
        suggestions.extend(wc_suggestions + kw_suggestions + struct_suggestions + read_suggestions)
        seo_score = (keyword_score + structure_score) / 2
        overall_score = (seo_score + readability_score + word_count_score) / 3
        return QualityScore(overall_score=overall_score, seo_score=seo_score, readability_score=readability_score, structure_score=structure_score, issues=issues, suggestions=suggestions)
    
    def _check_word_count(self, article: GeneratedArticle) -> Tuple[float, List[str], List[str]]:
        issues, suggestions, score = [], [], 100.0
        wc = article.word_count
        if wc < settings.min_word_count:
            issues.append(f"Word count ({wc}) below minimum ({settings.min_word_count})")
            suggestions.append("Add more detailed content")
            score = max(0, (wc / settings.min_word_count) * 100)
        elif wc > settings.max_word_count:
            issues.append(f"Word count ({wc}) exceeds maximum ({settings.max_word_count})")
            suggestions.append("Consider breaking into multiple articles")
            score = max(0, 100 - ((wc - settings.max_word_count) / 100))
        return score, issues, suggestions
    
    def _check_keyword(self, article: GeneratedArticle, primary_keyword: str) -> Tuple[float, List[str], List[str]]:
        issues, suggestions, score = [], [], 100.0
        content, title = article.content.lower(), article.title.lower()
        keyword_lower = primary_keyword.lower()
        if keyword_lower not in title:
            issues.append("Primary keyword not in title")
            suggestions.append(f"Include '{primary_keyword}' in title")
            score -= 20
        if keyword_lower not in " ".join(content.split()[:100]):
            issues.append("Primary keyword not in first 100 words")
            suggestions.append(f"Mention '{primary_keyword}' early")
            score -= 15
        seo_meta = article.seo_metadata
        keyword_density = seo_meta.get('keyword_density', 0) if isinstance(seo_meta, dict) else 0
        if keyword_density < settings.target_keyword_density_min:
            issues.append(f"Keyword density ({keyword_density:.1%}) too low")
            suggestions.append(f"Increase mentions to reach 1-2% density")
            score -= 15
        elif keyword_density > settings.target_keyword_density_max:
            issues.append(f"Keyword density ({keyword_density:.1%}) too high")
            suggestions.append("Reduce mentions to avoid over-optimization")
            score -= 10
        headers = re.findall(r'^#{1,3} (.+)$', article.content, re.MULTILINE)
        if len([h for h in headers if keyword_lower in h.lower()]) < 2:
            issues.append("Primary keyword should appear in at least 2 headers")
            suggestions.append(f"Include '{primary_keyword}' in more headers")
            score -= 10
        return max(0, score), issues, suggestions
    
    def _check_structure(self, article: GeneratedArticle) -> Tuple[float, List[str], List[str]]:
        issues, suggestions, score = [], [], 100.0
        content = article.content
        h1_count = len(re.findall(r'^# [^#]', content, re.MULTILINE))
        if h1_count == 0:
            issues.append("No H1 heading found")
            suggestions.append("Add a clear H1 title")
            score -= 30
        elif h1_count > 1:
            issues.append(f"Multiple H1 headings ({h1_count})")
            suggestions.append("Use only one H1 per article")
            score -= 20
        h2_count = len(re.findall(r'^## [^#]', content, re.MULTILINE))
        if h2_count < 3:
            issues.append(f"Too few H2 headers ({h2_count})")
            suggestions.append("Add more main sections (aim for 5-8)")
            score -= 15
        h3_count = len(re.findall(r'^### [^#]', content, re.MULTILINE))
        if h3_count < 2:
            suggestions.append("Consider adding H3 subsections")
            score -= 5
        seo_meta = article.seo_metadata
        if isinstance(seo_meta, dict):
            meta_desc = seo_meta.get('meta_description', '')
            if len(meta_desc) < settings.meta_description_min_length:
                issues.append(f"Meta description too short ({len(meta_desc)} chars)")
                suggestions.append("Expand to 150-160 characters")
                score -= 10
            elif len(meta_desc) > settings.meta_description_max_length:
                issues.append(f"Meta description too long ({len(meta_desc)} chars)")
                suggestions.append("Shorten to 150-160 characters")
                score -= 10
        return max(0, score), issues, suggestions
    
    def _check_readability(self, article: GeneratedArticle) -> Tuple[float, List[str], List[str]]:
        issues, suggestions, score = [], [], 100.0
        text = re.sub(r'#+ ', '', article.content)
        text = re.sub(r'\*\*', '', text)
        text = re.sub(r'[*_]', '', text)
        sentences = [s.strip() for s in re.split(r'[.!?]+', text) if s.strip()]
        if not sentences:
            return 0, ["No readable content found"], ["Add substantive content"]
        avg_length = sum(len(s.split()) for s in sentences) / len(sentences)
        if avg_length > 25:
            issues.append(f"Average sentence length high ({avg_length:.1f} words)")
            suggestions.append("Use shorter sentences (aim for 15-20 words)")
            score -= 15
        paragraphs = [p.strip() for p in text.split('\n\n') if p.strip()]
        if paragraphs:
            long_paras = [p for p in paragraphs if len(p.split()) > 150]
            if len(long_paras) > len(paragraphs) * 0.3:
                suggestions.append("Break up long paragraphs")
                score -= 10
        passive = len(re.findall(r'\b(is|are|was|were|be|been|being)\s+\w+ed\b', text, re.IGNORECASE))
        if passive > len(sentences) * 0.3:
            suggestions.append("Consider using more active voice")
            score -= 5
        return max(0, score), issues, suggestions

class FAQGenerator:
    def _get_variation_seed(self, topic: str, job_id: str = None, timestamp: float = None) -> int:
        import time
        seed_str = topic
        if job_id:
            seed_str += job_id
        if timestamp is None:
            timestamp = time.time()
        seed_str += str(int(timestamp * 1000) % 100000)
        seed_hash = hashlib.md5(seed_str.encode()).hexdigest()[:8]
        return int(seed_hash, 16) % 10000
    
    def generate(self, topic: str, serp_analysis: SERPAnalysis) -> FAQSection:
        seed = self._get_variation_seed(topic)
        random.seed(seed)
        questions = self._extract_questions(serp_analysis)
        if len(questions) < 3:
            questions.extend(self._generate_fallback_questions(topic, serp_analysis))
        num_faqs = random.randint(5, 10)
        faq_items = []
        for q in questions[:num_faqs]:
            answer = self._generate_answer(q, topic, serp_analysis, seed)
            faq_items.append(FAQItem(question=q, answer=answer))
        return FAQSection(items=faq_items[:10])
    
    def _extract_questions(self, serp_analysis: SERPAnalysis) -> List[str]:
        all_text = " ".join([f"{r.title} {r.snippet}" for r in serp_analysis.results])
        titles_text = "\n".join([f"{i+1}. {r.title}" for i, r in enumerate(serp_analysis.results)])
        prompt = f"""Analyze these search results and extract 5-7 common questions that users are asking about this topic:

Search Results:
{titles_text}

Extract questions that:
1. Are commonly asked by users searching for this topic
2. Appear in "People Also Ask" sections or similar queries
3. Are implied by the search results
4. Would be valuable to answer in an FAQ section

Respond with JSON:
{{
    "questions": ["Question 1?", "Question 2?", "Question 3?", ...]
}}"""
        try:
            response = llm.generate_json(prompt, "You are an SEO expert who identifies common user questions from search results.")
            return response.get("questions", [])
        except:
            return []
    
    def _generate_answer(self, question: str, topic: str, serp_analysis: SERPAnalysis, seed: int) -> str:
        random.seed(seed + hash(question) % 1000)
        primary_kw = ", ".join(serp_analysis.primary_keywords[:3])
        answer_styles = [
            "direct and informative",
            "detailed with examples",
            "practical and actionable",
            "concise and to the point"
        ]
        style = random.choice(answer_styles)
        prompt = f"""Provide a unique, {style} answer (2-3 sentences) to this question about "{topic}":

Question: {question}
Primary Keywords: {primary_kw}

The answer should:
1. Be {style}
2. Include relevant keywords naturally
3. Be 2-3 sentences maximum
4. Provide genuine value - avoid generic responses
5. Sound human-written, not AI-generated

Respond with just the answer text, no question repetition."""
        try:
            temp = 0.7 + (seed % 8) * 0.02
            answer = llm.generate(prompt, "You are an expert providing helpful, unique answers that sound human-written.", temp=temp, max_tok=150).strip()
            if len(answer) < 20:
                answer = f"{answer} This is an important aspect of {topic} that many people want to understand."
            return answer
        except:
            return f"This is a common question about {topic}. The answer depends on specific circumstances and requirements."
    
    def _generate_fallback_questions(self, topic: str, serp_analysis: SERPAnalysis) -> List[str]:
        questions = [
            f"What is {topic}?",
            f"How does {topic} work?",
            f"What are the benefits of {topic}?",
            f"How to choose the best {topic}?",
            f"What are common issues with {topic}?"
        ]
        if serp_analysis.common_topics:
            for topic_name in serp_analysis.common_topics[:3]:
                questions.append(f"What should I know about {topic_name.lower()}?")
        return questions[:5]

serp_analyzer = SERPAnalyzer()
outline_generator = OutlineGenerator()
content_writer = ContentWriter()
linking_strategist = LinkingStrategist()
quality_validator = QualityValidator()
faq_generator = FAQGenerator()

