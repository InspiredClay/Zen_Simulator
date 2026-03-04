"""
Generate 60-question inventory from IPIP-NEO-120 with balanced sampling.
Selects 2 questions per facet (30 facets total).
"""

import json
from typing import List, Dict, Any
from pathlib import Path


# Facet definitions mapped to domains
FACETS = {
    # Openness (O)
    "Imagination": "O",
    "Artistic_Interests": "O",
    "Emotionality": "O",
    "Adventurousness": "O",
    "Intellect": "O",
    "Liberalism": "O",
    
    # Conscientiousness (C)
    "Self_Efficacy": "C",
    "Orderliness": "C",
    "Dutifulness": "C",
    "Achievement_Striving": "C",
    "Self_Discipline": "C",
    "Cautiousness": "C",
    
    # Extraversion (E)
    "Friendliness": "E",
    "Gregariousness": "E",
    "Assertiveness": "E",
    "Activity_Level": "E",
    "Excitement_Seeking": "E",
    "Cheerfulness": "E",
    
    # Agreeableness (A)
    "Trust": "A",
    "Morality": "A",
    "Altruism": "A",
    "Cooperation": "A",
    "Modesty": "A",
    "Sympathy": "A",
    
    # Neuroticism (N)
    "Anxiety": "N",
    "Anger": "N",
    "Depression": "N",
    "Self_Consciousness": "N",
    "Immoderation": "N",
    "Vulnerability": "N",
}

# Sample IPIP-NEO questions (simplified for demonstration)
# In a real implementation, you would use the full IPIP-NEO-120 inventory
QUESTION_POOL = {
    "Imagination": [
        "Have a vivid imagination",
        "Enjoy wild flights of fantasy",
    ],
    "Artistic_Interests": [
        "Believe in the importance of art",
        "Like music",
    ],
    "Emotionality": [
        "Experience my emotions intensely",
        "Seldom get emotional",
    ],
    "Adventurousness": [
        "Prefer variety to routine",
        "Enjoy being reckless",
    ],
    "Intellect": [
        "Like to solve complex problems",
        "Avoid philosophical discussions",
    ],
    "Liberalism": [
        "Tend to vote for liberal political candidates",
        "Believe that there is no absolute right or wrong",
    ],
    "Self_Efficacy": [
        "Complete tasks successfully",
        "Often fail to finish things",
    ],
    "Orderliness": [
        "Like order",
        "Often forget to put things back in their proper place",
    ],
    "Dutifulness": [
        "Try to follow the rules",
        "Break rules",
    ],
    "Achievement_Striving": [
        "Work hard",
        "Do just enough work to get by",
    ],
    "Self_Discipline": [
        "Am able to resist temptations",
        "Procrastinate",
    ],
    "Cautiousness": [
        "Avoid taking risks",
        "Act without thinking",
    ],
    "Friendliness": [
        "Make friends easily",
        "Avoid contacts with others",
    ],
    "Gregariousness": [
        "Love large parties",
        "Prefer to be alone",
    ],
    "Assertiveness": [
        "Take charge",
        "Wait for others to lead the way",
    ],
    "Activity_Level": [
        "Am always on the go",
        "Like to take it easy",
    ],
    "Excitement_Seeking": [
        "Love excitement",
        "Seek adventure",
    ],
    "Cheerfulness": [
        "Radiate joy",
        "Seldom feel blue",
    ],
    "Trust": [
        "Trust others",
        "Distrust people",
    ],
    "Morality": [
        "Believe that others have good intentions",
        "Use flattery to get ahead",
    ],
    "Altruism": [
        "Make people feel welcome",
        "Take no time for others",
    ],
    "Cooperation": [
        "Hate to seem pushy",
        "Obstruct others' plans",
    ],
    "Modesty": [
        "Dislike being the center of attention",
        "Think highly of myself",
    ],
    "Sympathy": [
        "Feel others' emotions",
        "Am not interested in other people's problems",
    ],
    "Anxiety": [
        "Worry about things",
        "Rarely worry",
    ],
    "Anger": [
        "Get angry easily",
        "Rarely get irritated",
    ],
    "Depression": [
        "Often feel blue",
        "Feel comfortable with myself",
    ],
    "Self_Consciousness": [
        "Am easily intimidated",
        "Seldom feel self-conscious",
    ],
    "Immoderation": [
        "Often eat too much",
        "Rarely overindulge",
    ],
    "Vulnerability": [
        "Panic easily",
        "Remain calm under pressure",
    ],
}


def generate_questions(output_path: Path) -> List[Dict[str, Any]]:
    """
    Generate 60 questions with balanced sampling (2 per facet).
    
    Returns:
        List of question dictionaries
    """
    questions = []
    question_id = 1
    
    for facet, domain in FACETS.items():
        facet_questions = QUESTION_POOL.get(facet, [])
        if len(facet_questions) < 2:
            # Fallback if we don't have enough questions
            facet_questions = [f"Sample question for {facet} 1", f"Sample question for {facet} 2"]
        
        for i, text in enumerate(facet_questions[:2]):  # Take first 2
            # Determine if reverse scored (second question in pair often reverse)
            reverse_scored = (i == 1)
            
            questions.append({
                "id": question_id,
                "text": text,
                "facet": facet,
                "domain": domain,
                "reverse_scored": reverse_scored,
            })
            question_id += 1
    
    # Ensure we have exactly 60 questions
    assert len(questions) == 60, f"Expected 60 questions, got {len(questions)}"
    
    # Save to JSON
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(questions, f, indent=2, ensure_ascii=False)
    
    print(f"Generated {len(questions)} questions at {output_path}")
    
    # Print statistics
    domain_counts = {}
    facet_counts = {}
    for q in questions:
        domain_counts[q["domain"]] = domain_counts.get(q["domain"], 0) + 1
        facet_counts[q["facet"]] = facet_counts.get(q["facet"], 0) + 1
    
    print("\nDomain distribution:")
    for domain, count in sorted(domain_counts.items()):
        print(f"  {domain}: {count} questions")
    
    print("\nFacet distribution (should be 2 each):")
    for facet, count in sorted(facet_counts.items()):
        print(f"  {facet}: {count} questions")
    
    return questions


if __name__ == "__main__":
    # Generate default inventory
    output_path = Path(__file__).parent / "ocean_60.json"
    generate_questions(output_path)