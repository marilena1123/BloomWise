import re
import json
import openai
import time
import requests
from openai import OpenAI
import os
import time
import argparse

bloom_stages = {
    "Remembering": "You are at the Remembering level. Solve the problem by retrieving, recognizing, and recalling relevant math facts, formulas, definitions, similar problems or the exact same problem from memory. Clearly express what information or problems you recall that is relevant to solving this specific problem.",
    "Understanding": "You are at the Understanding level. Solve the problem by constructing meaning from the problem statement and relevant math concepts. Show your thinking by interpreting, exemplifying, classifying, summarizing, inferring, comparing, and explaining the concepts involved and what the problem is asking for.",
    "Applying": "You are at the Applying level. Solve the problem by carrying out or using a known procedure. Clearly show how to apply this procedure to this specific problem step by step.",
    "Analyzing": "You are at the Analyzing level. Solve the problem by breaking it into parts, determining how the parts relate to one another, and identifying patterns or relationships. Show your thought process by differentiating, organizing, and attributing relationships between the math elements.",
    "Evaluating": "You are at the Evaluating level. Solve the problem by making judgments about different approaches or potential solutions. Express your thought process by checking, critiquing, and explaining why one approach or answer is better or more appropriate than others.",
    "Creating": "You are at the Creating level. Solve the problem by putting together elements to form a new solution strategy or structure. Show your thinking as you generate, plan, or produce a novel approach to this problem."
}

def evaluate_solution(model_solution_number, correct_solution):
    if model_solution_number is None:
        return "incorrect"
    try:
        correct_answer = float(correct_solution)
        model_answer = float(model_solution_number)
        tolerance = 1e-5
        return "correct" if abs(model_answer - correct_answer) < tolerance else "incorrect"
    except ValueError:
        return "incorrect"
    
def extract_numerical_answer(text):
    anchor = "The final answer is:"
    if anchor in text:
        answer_part = text.split(anchor)[-1].strip()
    else:
        answer_part = text

    # Clean and extract numbers
    cleaned_text = re.sub(r'[\$,]', '', answer_part)
    numbers = re.findall(r'-?\d+\.?\d*(?:[eE][-+]?\d+)?', cleaned_text)

    if numbers:
        last_number = numbers[-1]
        try:
            return float(last_number) if '.' in last_number or 'e' in last_number.lower() else int(last_number)
        except ValueError:
            print("Error converting the last number to numeric type.")
            return None
    return None


def generate_solution(problem, prompt):
    client = OpenAI(api_key=os.getenv('LITELLM_API_KEY'),base_url= os.getenv('LITELLM_BASE_URL'))
    user_prompt = f"""
You are a tutor. Solve the given math problem in class using only cognitive skills associated with the specified Bloom's level. Explicitly express your thought process out loud as you solve it, so the student can follow your reasoning.
{prompt}

Problem:
{problem}

Provide the final numerical answer at the end in the format: "The final answer is:"
"""
    messages = [{"role": "user", "content": user_prompt}]

    response = client.chat.completions.create(
        model="gemma3-27b-it",
        messages=messages,
        temperature=0.7,
        n=1
    )

    response_text = response.choices[0].message.content 
    print(response_text)
    return response_text

def process_json_file(file_path, limit=1319):
    results = []
    problem_count = 0

    with open(file_path, 'r') as file:
        for i, line in enumerate(file):
            if i >= limit:
                break
            data = json.loads(line)
            attempts = []
            for stage, prompt in bloom_stages.items():
                model_output_text = generate_solution(data['input'], prompt)
                model_solution_number = extract_numerical_answer(model_output_text)
                evaluation_result = evaluate_solution(model_solution_number, data['target'])
                attempt = {
                    "model_output_text": model_output_text,
                    "model_solution_number": model_solution_number,
                    "evaluation_result": evaluation_result,
                    "bloom_stage": stage,
                }
                attempts.append(attempt)

            results.append({
                "problem": data['input'],
                "correct_answer": data['target'],
                "attempts": attempts
            })
            problem_count += 1
            print(f"Finished processing problem {i+1}/{limit}")
    return results



def save_results_metadata(results):
    with open('results.json', 'w') as f:
        json.dump(results, f, indent=4)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Solve math problems using Bloom's taxonomy.")
    parser.add_argument('--file_path', type=str, default='data/gsm8k/test.jsonl', help='Path to the input JSONL file')
    parser.add_argument('--limit', type=int, default=1319, help='number of problems to solve')
    args = parser.parse_args()

    results = process_json_file(args.file_path, limit=args.limit)
    save_results_metadata(results)

