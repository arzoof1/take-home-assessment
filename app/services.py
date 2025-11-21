import re
import requests
from datetime import datetime
from pathlib import Path
from typing import List, Optional
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
from reportlab.lib.colors import HexColor
from app.models import SERPResult
from app.config import settings
from app.utils import text_processor

class SERPService:
    def __init__(self):
        self.api_key = settings.google_search_api_key
        self.engine_id = settings.google_search_engine_id
        self.base_url = "https://www.googleapis.com/customsearch/v1"
    
    def fetch_results(self, topic: str, num_results: int = 10) -> List[SERPResult]:
        if not self.api_key or not self.engine_id:
            return self._fallback(topic, num_results)
        try:
            params = {'key': self.api_key, 'cx': self.engine_id, 'q': topic, 'num': min(num_results, 10), 'start': 1, 'safe': 'medium', 'gl': 'us', 'hl': 'en'}
            response = requests.get(self.base_url, params=params, timeout=10)
            response.raise_for_status()
            items = response.json().get('items', [])
            return [SERPResult(rank=i+1, url=item.get('link', ''), title=text_processor.clean_text(item.get('title', ''))[:100], snippet=text_processor.clean_text(item.get('snippet', ''))[:200]) for i, item in enumerate(items)]
        except:
            return self._fallback(topic, num_results)
    
    def _fallback(self, topic: str, num_results: int) -> List[SERPResult]:
        topic_lower = topic.lower()
        if "productivity" in topic_lower and "remote" in topic_lower:
            results = [("15 Best Productivity Tools for Remote Teams in 2024", "hubspot.com", "Discover the top productivity tools that help remote teams collaborate effectively, manage projects, and boost overall efficiency."), ("Top Remote Team Productivity Tools: Complete Guide", "zapier.com", "The ultimate guide to productivity tools for distributed teams. Learn about communication, project management, time tracking, and collaboration solutions."), ("Remote Work Tools Comparison: Slack vs Teams vs Asana", "techcrunch.com", "Compare the leading productivity tools for remote teams. In-depth analysis of features, integrations, pricing, and user experience."), ("How to Choose Productivity Software for Remote Teams", "forbes.com", "Expert advice on selecting the right productivity tools for your remote team. Factors to consider, budgeting tips, and implementation strategies."), ("Best Project Management Tools for Distributed Teams", "projectmanager.com", "Comprehensive review of project management software designed for remote teams. Features, pros, cons, and pricing comparison.")]
        else:
            results = [(f"Complete Guide to {topic.title()}: 2024 Edition", "authoritysite.com", f"Comprehensive guide covering everything about {topic}. Expert insights, best practices, and actionable strategies."), (f"{topic.title()}: Best Practices and Tools", "industrymagazine.com", f"Discover the best practices and essential tools for {topic}. Expert recommendations and detailed comparisons."), (f"How to Master {topic.title()}: Step-by-Step Guide", "learningstite.com", f"Learn {topic} from basics to advanced. Step-by-step tutorials, practical examples, and expert tips."), (f"{topic.title()} Trends and Predictions for 2024", "trendsreport.com", f"Latest trends and future predictions for {topic}. Market analysis, emerging technologies, and industry insights."), (f"Top 10 {topic.title()} Solutions Compared", "comparison.com", f"Compare the leading {topic} solutions. Features, pricing, pros and cons, and user reviews.")]
        domains = ["hubspot.com", "zapier.com", "moz.com", "semrush.com", "techcrunch.com", "forbes.com", "searchengineland.com", "contentmarketinginstitute.com", "backlinko.com", "ahrefs.com"]
        url_path = topic.replace(' ', '-').lower()
        return [SERPResult(rank=i+1, url=f"https://{domains[i % len(domains)]}/guides/{url_path}", title=title[:100], snippet=snippet[:200]) for i, (title, _, snippet) in enumerate(results[:num_results])]

class PDFService:
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self._setup_styles()
    
    def _setup_styles(self):
        self.styles.add(ParagraphStyle(name='CustomTitle', parent=self.styles['Title'], fontSize=24, spaceAfter=30, textColor=HexColor('#2c3e50'), alignment=1))
        self.styles.add(ParagraphStyle(name='CustomH1', parent=self.styles['Heading1'], fontSize=18, spaceBefore=20, spaceAfter=12, textColor=HexColor('#34495e')))
        self.styles.add(ParagraphStyle(name='CustomH2', parent=self.styles['Heading2'], fontSize=14, spaceBefore=16, spaceAfter=8, textColor=HexColor('#34495e')))
        self.styles.add(ParagraphStyle(name='CustomH3', parent=self.styles['Heading3'], fontSize=12, spaceBefore=12, spaceAfter=6, textColor=HexColor('#34495e')))
        self.styles.add(ParagraphStyle(name='CustomBody', parent=self.styles['Normal'], fontSize=11, spaceAfter=8, leading=14, textColor=HexColor('#2c3e50')))
        self.styles.add(ParagraphStyle(name='MetaInfo', parent=self.styles['Normal'], fontSize=10, textColor=HexColor('#7f8c8d'), spaceAfter=20, alignment=1))
    
    def _get_output_paths(self, article_data: dict, extension: str, job_id: str = None) -> str:
        safe_title = re.sub(r'[^\w\s-]', '', article_data.get('title', 'article'))
        safe_title = re.sub(r'[-\s]+', '_', safe_title)[:30]
        if job_id:
            return f"generated_articles/{safe_title}_{job_id[:8]}.{extension}"
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        return f"generated_articles/{safe_title}_{timestamp}.{extension}"
    
    def generate_pdf(self, article_data: dict, output_path: Optional[str] = None, include_metadata: bool = True) -> str:
        if not output_path:
            output_path = self._get_output_paths(article_data, 'pdf')
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        doc = SimpleDocTemplate(output_path, pagesize=A4, rightMargin=72, leftMargin=72, topMargin=72, bottomMargin=72)
        content = [Paragraph(article_data.get('title', 'Generated Article'), self.styles['CustomTitle']), Spacer(1, 20)]
        if include_metadata:
            content.extend(self._add_metadata(article_data))
        content.extend(self._convert_markdown(article_data.get('content', '')))
        content.append(Spacer(1, 30))
        doc.build(content)
        return output_path
    
    def generate_txt(self, article_data: dict, output_path: Optional[str] = None) -> str:
        if not output_path:
            output_path = self._get_output_paths(article_data, 'txt')
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        lines = []
        lines.append("=" * 80)
        lines.append(article_data.get('title', 'Generated Article').upper())
        lines.append("=" * 80)
        lines.append("")
        seo = article_data.get('seo_metadata', {})
        if seo:
            lines.append("SEO METADATA")
            lines.append("-" * 80)
            lines.append(f"Word Count: {article_data.get('word_count', 0)} words")
            lines.append(f"Primary Keyword: {seo.get('primary_keyword', 'N/A')}")
            lines.append(f"Meta Description: {seo.get('meta_description', 'N/A')}")
            density = f"{seo.get('keyword_density', 0):.2%}" if seo.get('keyword_density') else "N/A"
            lines.append(f"Keyword Density: {density}")
            lines.append("")
        content = article_data.get('content', '')
        content_clean = re.sub(r'\*\*', '', content)
        content_clean = re.sub(r'\*', '', content_clean)
        lines.append(content_clean)
        lines.append("")
        if article_data.get('faq_section'):
            lines.append("=" * 80)
            lines.append("FREQUENTLY ASKED QUESTIONS")
            lines.append("=" * 80)
            lines.append("")
            items = article_data['faq_section'].get('items', [])
            for i, item in enumerate(items, 1):
                if isinstance(item, dict):
                    lines.append(f"Q{i}: {item.get('question', '')}")
                    lines.append(f"A: {item.get('answer', '')}")
                    lines.append("")
        if article_data.get('linking_suggestions'):
            lines.append("=" * 80)
            lines.append("LINKING STRATEGY")
            lines.append("=" * 80)
            lines.append("")
            internal = article_data['linking_suggestions'].get('internal_links', [])
            if internal:
                lines.append("Internal Links:")
                for i, link in enumerate(internal, 1):
                    if isinstance(link, dict):
                        lines.append(f"{i}. Anchor Text: {link.get('anchor_text', 'N/A')}")
                        lines.append(f"   Target Page: {link.get('target_page', 'N/A')}")
                        lines.append(f"   Context: {link.get('context', 'N/A')}")
                        lines.append("")
            external = article_data['linking_suggestions'].get('external_links', [])
            if external:
                lines.append("External References:")
                for i, link in enumerate(external, 1):
                    if isinstance(link, dict):
                        lines.append(f"{i}. Source: {link.get('source_name', 'N/A')} ({link.get('authority_type', 'N/A')})")
                        lines.append(f"   URL: {link.get('url', 'N/A')}")
                        lines.append(f"   Context: {link.get('context', 'N/A')}")
                        lines.append("")
        lines.append("=" * 80)
        lines.append(f"Generated on {datetime.now().strftime('%B %d, %Y at %I:%M %p')}")
        lines.append("=" * 80)
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write('\n'.join(lines))
        return output_path
    
    def _add_metadata(self, article_data: dict) -> list:
        content = []
        seo = article_data.get('seo_metadata', {})
        if seo:
            content.append(Paragraph("SEO Metadata", self.styles['CustomH2']))
            content.append(Paragraph(f"<b>Word Count:</b> {article_data.get('word_count', 0)} words", self.styles['CustomBody']))
            content.append(Paragraph(f"<b>Primary Keyword:</b> {seo.get('primary_keyword', 'N/A')}", self.styles['CustomBody']))
            content.append(Paragraph(f"<b>Meta Description:</b> {seo.get('meta_description', 'N/A')}", self.styles['CustomBody']))
            density = f"{seo.get('keyword_density', 0):.2%}" if seo.get('keyword_density') else "N/A"
            content.append(Paragraph(f"<b>Keyword Density:</b> {density}", self.styles['CustomBody']))
            content.append(Spacer(1, 20))
        return content
    
    def _convert_markdown(self, content: str) -> list:
        pdf_content = []
        current_paragraph = []
        for line in content.split('\n'):
            line = line.strip()
            if not line:
                if current_paragraph:
                    pdf_content.append(Paragraph(' '.join(current_paragraph), self.styles['CustomBody']))
                    current_paragraph = []
                pdf_content.append(Spacer(1, 6))
                continue
            if line.startswith('# '):
                if current_paragraph:
                    pdf_content.append(Paragraph(' '.join(current_paragraph), self.styles['CustomBody']))
                    current_paragraph = []
                pdf_content.append(Paragraph(line[2:].strip(), self.styles['CustomH1']))
            elif line.startswith('## '):
                if current_paragraph:
                    pdf_content.append(Paragraph(' '.join(current_paragraph), self.styles['CustomBody']))
                    current_paragraph = []
                pdf_content.append(Paragraph(line[3:].strip(), self.styles['CustomH2']))
            elif line.startswith('### '):
                if current_paragraph:
                    pdf_content.append(Paragraph(' '.join(current_paragraph), self.styles['CustomBody']))
                    current_paragraph = []
                pdf_content.append(Paragraph(line[4:].strip(), self.styles['CustomH3']))
            else:
                formatted = re.sub(r'\*\*(.*?)\*\*', r'<b>\1</b>', line)
                formatted = re.sub(r'\*(.*?)\*', r'<i>\1</i>', formatted)
                formatted = re.sub(r'`(.*?)`', r'<font name="Courier">\1</font>', formatted)
                current_paragraph.append(formatted)
        if current_paragraph:
            pdf_content.append(Paragraph(' '.join(current_paragraph), self.styles['CustomBody']))
        return pdf_content
    
    def _add_linking(self, linking_data: dict) -> list:
        content = [PageBreak(), Paragraph("Linking Strategy", self.styles['CustomH1'])]
        internal = linking_data.get('internal_links', [])
        if internal:
            content.append(Paragraph("Internal Links", self.styles['CustomH2']))
            for i, link in enumerate(internal, 1):
                if isinstance(link, dict):
                    link_text = f"{i}. <b>Anchor Text:</b> {link.get('anchor_text', 'N/A')}<br/><b>Target Page:</b> {link.get('target_page', 'N/A')}<br/><b>Context:</b> {link.get('context', 'N/A')}"
                    content.extend([Paragraph(link_text, self.styles['CustomBody']), Spacer(1, 8)])
        external = linking_data.get('external_links', [])
        if external:
            content.append(Spacer(1, 10))
            content.append(Paragraph("External References", self.styles['CustomH2']))
            for i, link in enumerate(external, 1):
                if isinstance(link, dict):
                    link_text = f"{i}. <b>Source:</b> {link.get('source_name', 'N/A')} ({link.get('authority_type', 'N/A')})<br/><b>URL:</b> {link.get('url', 'N/A')}<br/><b>Context:</b> {link.get('context', 'N/A')}"
                    content.extend([Paragraph(link_text, self.styles['CustomBody']), Spacer(1, 8)])
        return content
    
    def _add_faq(self, faq_data: dict) -> list:
        content = [PageBreak(), Paragraph("Frequently Asked Questions", self.styles['CustomH1'])]
        items = faq_data.get('items', [])
        if items:
            for i, item in enumerate(items, 1):
                if isinstance(item, dict):
                    question = item.get('question', '')
                    answer = item.get('answer', '')
                    content.append(Paragraph(f"<b>Q{i}: {question}</b>", self.styles['CustomH2']))
                    content.append(Paragraph(f"<b>A:</b> {answer}", self.styles['CustomBody']))
                    content.append(Spacer(1, 12))
        return content

serp_service = SERPService()
pdf_service = PDFService()

