import spacy
import re
from flask import Flask, request, jsonify, render_template_string
from datetime import datetime
from collections import Counter
import math
from typing import Dict, List, Tuple, Any
import json

webapp = Flask(__name__)

try:
    text_processor = spacy.load("en_core_web_sm")
except OSError:
    text_processor = None

class TextAnalyzer:
    def __init__(self):
        self.tech_stack = {
            'lang': ['python', 'java', 'javascript', 'c++', 'c#', 'php', 'ruby', 'go', 'rust', 'swift'],
            'frontend': ['html', 'css', 'react', 'angular', 'vue', 'node.js', 'express', 'django', 'flask'],
            'database': ['sql', 'mongodb', 'postgresql', 'mysql', 'pandas', 'numpy', 'matplotlib', 'tableau'],
            'infra': ['aws', 'azure', 'gcp', 'docker', 'kubernetes', 'jenkins', 'terraform'],
            'intelligence': ['machine learning', 'deep learning', 'tensorflow', 'pytorch', 'scikit-learn', 'opencv']
        }
        
        self.study_terms = ['bachelor', 'master', 'phd', 'degree', 'university', 'college', 'certification']
        self.work_terms = ['experience', 'worked', 'developed', 'managed', 'led', 'implemented', 'created']
    
    def find_contact(self, content: str) -> Dict[str, str]:
        mail_regex = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        phone_regex = r'(\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}'
        
        mail_list = re.findall(mail_regex, content)
        phone_list = re.findall(phone_regex, content)
        
        return {
            'email': mail_list[0] if mail_list else '',
            'phone': phone_list[0] if phone_list else ''
        }
    
    def find_abilities(self, content: str) -> Dict[str, List[str]]:
        lowercase_content = content.lower()
        ability_map = {}
        
        for category, abilities in self.tech_stack.items():
            discovered = [ability for ability in abilities if ability in lowercase_content]
            ability_map[category] = discovered
        
        return ability_map
    
    def find_work_history(self, content: str) -> List[Dict[str, Any]]:
        content_lines = content.split('\n')
        history_list = []
        
        for line in content_lines:
            if any(term in line.lower() for term in self.work_terms):
                year_regex = r'\b(19|20)\d{2}\b'
                year_matches = re.findall(year_regex, line)
                
                history_list.append({
                    'description': line.strip(),
                    'years_mentioned': year_matches
                })
        
        return history_list
    
    def find_education(self, content: str) -> List[str]:
        content_lines = content.split('\n')
        education_list = []
        
        for line in content_lines:
            if any(term in line.lower() for term in self.study_terms):
                education_list.append(line.strip())
        
        return education_list

class ProfileEvaluator:
    def __init__(self):
        self.weight_system = {
            'tech_matching': 40,
            'work_quality': 25,
            'academic_level': 15,
            'structure_quality': 10,
            'term_density': 10
        }
    
    def evaluate_tech_match(self, profile_abilities: Dict, target_needs: List[str]) -> Tuple[int, List[str]]:
        if not target_needs:
            return 20, []
        
        all_abilities = []
        for ability_list in profile_abilities.values():
            all_abilities.extend(ability_list)
        
        matched_list = []
        needs_lower = [need.lower() for need in target_needs]
        
        for ability in all_abilities:
            if ability.lower() in needs_lower:
                matched_list.append(ability)
        
        match_percentage = len(matched_list) / len(target_needs) if target_needs else 0
        points = min(int(match_percentage * self.weight_system['tech_matching']), self.weight_system['tech_matching'])
        
        return points, matched_list
    
    def evaluate_work_quality(self, work_history: List[Dict]) -> int:
        if not work_history:
            return 5
        
        power_words = ['developed', 'managed', 'led', 'implemented', 'created', 'designed', 'optimized']
        
        accumulated_points = 0
        for work_item in work_history:
            desc = work_item['description'].lower()
            power_count = sum(1 for word in power_words if word in desc)
            accumulated_points += min(power_count * 3, 15)
        
        return min(accumulated_points, self.weight_system['work_quality'])
    
    def evaluate_academic_level(self, academic_info: List[str]) -> int:
        if not academic_info:
            return 0
        
        points = 0
        combined_text = ' '.join(academic_info).lower()
        
        if 'bachelor' in combined_text or 'b.s.' in combined_text or 'b.a.' in combined_text:
            points += 8
        if 'master' in combined_text or 'm.s.' in combined_text or 'm.a.' in combined_text:
            points += 12
        if 'phd' in combined_text or 'doctorate' in combined_text:
            points += 15
        
        return min(points, self.weight_system['academic_level'])
    
    def evaluate_structure_quality(self, content: str) -> int:
        points = 0
        
        key_sections = ['experience', 'education', 'skills', 'contact']
        for section in key_sections:
            if section in content.lower():
                points += 2
        
        word_total = len(content.split())
        if 200 <= word_total <= 800:
            points += 2
        
        return min(points, self.weight_system['structure_quality'])
    
    def calculate_overall_score(self, profile_info: Dict, target_needs: List[str] = None) -> Dict[str, Any]:
        if target_needs is None:
            target_needs = []
        
        tech_points, matched_abilities = self.evaluate_tech_match(profile_info['abilities'], target_needs)
        work_points = self.evaluate_work_quality(profile_info['work_history'])
        academic_points = self.evaluate_academic_level(profile_info['academic_info'])
        structure_points = self.evaluate_structure_quality(profile_info['raw_content'])
        
        term_points = min(len(matched_abilities) * 2, self.weight_system['term_density'])
        
        final_score = tech_points + work_points + academic_points + structure_points + term_points
        
        return {
            'total_score': final_score,
            'max_score': sum(self.weight_system.values()),
            'percentage': round((final_score / sum(self.weight_system.values())) * 100, 1),
            'breakdown': {
                'tech_matching': tech_points,
                'work_quality': work_points,
                'academic_level': academic_points,
                'structure_quality': structure_points,
                'term_density': term_points
            },
            'matched_abilities': matched_abilities
        }

class ImprovementEngine:
    def create_recommendations(self, profile_info: Dict, evaluation_result: Dict, target_needs: List[str] = None) -> List[str]:
        recommendations = []
        score_breakdown = evaluation_result['breakdown']
        
        if score_breakdown['tech_matching'] < 25:
            if target_needs:
                missing_abilities = set(need.lower() for need in target_needs) - set(
                    ability.lower() for ability_list in profile_info['abilities'].values() for ability in ability_list
                )
                if missing_abilities:
                    recommendations.append(f"Consider adding these skills: {', '.join(list(missing_abilities)[:5])}")
            recommendations.append("Expand technical skillset for better job matching")
        
        if score_breakdown['work_quality'] < 15:
            recommendations.append("Use stronger action words (developed, managed, implemented, created)")
            recommendations.append("Include quantifiable achievements and metrics")
            recommendations.append("Provide more comprehensive work experience details")
        
        if score_breakdown['academic_level'] < 10:
            recommendations.append("Add educational qualifications and certifications")
            recommendations.append("Include relevant academic projects or coursework")
        
        if score_breakdown['structure_quality'] < 8:
            recommendations.append("Structure resume with distinct sections (Contact, Experience, Education, Skills)")
            recommendations.append("Maintain optimal resume length (1-2 pages) with clean formatting")
            recommendations.append("Ensure contact details are clearly visible")
        
        if score_breakdown['term_density'] < 8:
            recommendations.append("Incorporate more industry-relevant keywords")
            recommendations.append("Use terminology that automated screening systems recognize")
        
        return recommendations

text_analyzer = TextAnalyzer()
profile_evaluator = ProfileEvaluator()
improvement_engine = ImprovementEngine()

@webapp.route('/')
def main_interface():
    return render_template_string('''
    <!DOCTYPE html>
    <html>
    <head>
        <title>Resume Analysis Platform</title>
        <style>
            body { font-family: Arial, sans-serif; max-width: 1200px; margin: 0 auto; padding: 20px; }
            .main-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; }
            .section { background: #f5f5f5; padding: 20px; border-radius: 8px; }
            textarea { width: 100%; height: 200px; margin: 10px 0; }
            input[type="text"] { width: 100%; padding: 8px; margin: 5px 0; }
            .action-btn { background: #007bff; color: white; padding: 10px 20px; border: none; border-radius: 4px; cursor: pointer; }
            .action-btn:hover { background: #0056b3; }
            .score-display { font-size: 24px; font-weight: bold; color: #28a745; }
            .recommendations { background: #fff3cd; padding: 15px; border-radius: 4px; margin: 10px 0; }
            .info-panel { background: white; padding: 10px; border-radius: 4px; margin: 10px 0; }
        </style>
    </head>
    <body>
        <h1>🔍 Resume Analysis Platform</h1>
        
        <div class="main-grid">
            <div class="section">
                <h3>Input Area</h3>
                <textarea id="resumeInput" placeholder="Enter resume content here..."></textarea>
                
                <h3>Target Requirements</h3>
                <textarea id="requirementsInput" placeholder="List job requirements (one per line)..."></textarea>
                
                <button class="action-btn" onclick="processResume()">Analyze Profile</button>
            </div>
            
            <div class="section">
                <h3>Analysis Output</h3>
                <div id="outputArea">
                    <p>Input resume content and click analyze to begin evaluation!</p>
                </div>
            </div>
        </div>

        <script>
            async function processResume() {
                const resumeContent = document.getElementById('resumeInput').value;
                const requirements = document.getElementById('requirementsInput').value;
                
                if (!resumeContent.trim()) {
                    alert('Please provide resume content');
                    return;
                }
                
                try {
                    const response = await fetch('/process', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({
                            resume_content: resumeContent,
                            target_requirements: requirements.split('\\n').filter(req => req.trim())
                        })
                    });
                    
                    const result = await response.json();
                    showResults(result);
                } catch (error) {
                    document.getElementById('outputArea').innerHTML = '<p style="color: red;">Processing failed. Please retry.</p>';
                }
            }
            
            function showResults(result) {
                const outputDiv = document.getElementById('outputArea');
                
                outputDiv.innerHTML = `
                    <div class="score-display">Score: ${result.evaluation.total_score}/${result.evaluation.max_score} (${result.evaluation.percentage}%)</div>
                    
                    <div class="info-panel">
                        <h4>Score Details:</h4>
                        <ul>
                            <li>Technical Match: ${result.evaluation.breakdown.tech_matching}/40</li>
                            <li>Work Quality: ${result.evaluation.breakdown.work_quality}/25</li>
                            <li>Academic Level: ${result.evaluation.breakdown.academic_level}/15</li>
                            <li>Structure Quality: ${result.evaluation.breakdown.structure_quality}/10</li>
                            <li>Term Density: ${result.evaluation.breakdown.term_density}/10</li>
                        </ul>
                    </div>
                    
                    <div class="recommendations">
                        <h4>📋 Improvement Recommendations:</h4>
                        <ul>
                            ${result.recommendations.map(rec => `<li>${rec}</li>`).join('')}
                        </ul>
                    </div>
                    
                    <div class="info-panel">
                        <h4>📈 Extracted Data:</h4>
                        <p><strong>Contact Info:</strong> ${result.profile_info.contact.email || 'Not detected'}</p>
                        <p><strong>Detected Skills:</strong> ${Object.values(result.profile_info.abilities).flat().join(', ') || 'None found'}</p>
                        <p><strong>Matched Skills:</strong> ${result.evaluation.matched_abilities.join(', ') || 'None'}</p>
                    </div>
                `;
            }
        </script>
    </body>
    </html>
    ''')

@webapp.route('/process', methods=['POST'])
def process_profile():
    try:
        request_data = request.json
        resume_content = request_data.get('resume_content', '')
        target_requirements = request_data.get('target_requirements', [])
        
        contact_details = text_analyzer.find_contact(resume_content)
        abilities = text_analyzer.find_abilities(resume_content)
        work_history = text_analyzer.find_work_history(resume_content)
        academic_info = text_analyzer.find_education(resume_content)
        
        profile_info = {
            'raw_content': resume_content,
            'contact': contact_details,
            'abilities': abilities,
            'work_history': work_history,
            'academic_info': academic_info
        }
        
        evaluation_result = profile_evaluator.calculate_overall_score(profile_info, target_requirements)
        recommendations = improvement_engine.create_recommendations(profile_info, evaluation_result, target_requirements)
        
        return jsonify({
            'profile_info': profile_info,
            'evaluation': evaluation_result,
            'recommendations': recommendations,
            'status': 'completed'
        })
        
    except Exception as error:
        return jsonify({
            'error': str(error),
            'status': 'failed'
        }), 500

@webapp.route('/api/extract', methods=['POST'])
def extract_data():
    try:
        request_data = request.json
        resume_content = request_data.get('resume_content', '')
        
        contact_details = text_analyzer.find_contact(resume_content)
        abilities = text_analyzer.find_abilities(resume_content)
        work_history = text_analyzer.find_work_history(resume_content)
        academic_info = text_analyzer.find_education(resume_content)
        
        return jsonify({
            'contact': contact_details,
            'abilities': abilities,
            'work_history': work_history,
            'academic_info': academic_info,
            'status': 'completed'
        })
        
    except Exception as error:
        return jsonify({
            'error': str(error),
            'status': 'failed'
        }), 500

if __name__ == '__main__':
    import socket
    
    def find_free_port():
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.bind(('', 0))
            s.listen(1)
            port = s.getsockname()[1]
        return port
    
    working_port = find_free_port()
    print(f"http://localhost:{working_port}")
    webapp.run(debug=False, port=working_port, host='0.0.0.0')