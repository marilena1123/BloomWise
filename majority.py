import json
import argparse
import re
import openai
import os

def evaluate_results(results, limit=1319):
    total_problems = len(results) if limit is None else min(len(results), limit)
    correct_count = 0
    extended_results = []

    for index, problem_data in enumerate(results[:total_problems]):
        problem = problem_data["problem"]
        correct_answer = problem_data["correct_answer"]
        attempts_data = []
        answer_tally = {}

        for attempt in problem_data["attempts"]:
            model_output_text = attempt["model_output_text"]
            model_solution_number = attempt["model_solution_number"]
            bloom_stage = attempt['bloom_stage']

            answer_tally[model_solution_number] = answer_tally.get(model_solution_number, 0) + 1

            attempts_data.append({
                "bloom_stage": bloom_stage,
                "model_output_text": model_output_text,
                "model_solution_number": model_solution_number,
            })

        majority_vote_solution = max(answer_tally, key=answer_tally.get, default=None)
        problem_correctly_solved = (majority_vote_solution == correct_answer)
        if problem_correctly_solved:
            correct_count += 1

        extended_results.append({
            "problem": problem,
            "correct_answer": correct_answer,
            "attempts": attempts_data,
            "majority_vote_solution": majority_vote_solution,
            "problem_correctly_solved": problem_correctly_solved
        })
        print(f"Processing problem {index + 1}/{total_problems}")

    accuracy = correct_count / total_problems if total_problems > 0 else 0
    return extended_results, accuracy

def main():
    parser = argparse.ArgumentParser(description="Evaluate results using majority voting")
    parser.add_argument('--input', type=str, required=True, help='Path to input JSON file')
    parser.add_argument('--limit', type=int, default=1319, help='Limit number of problems to evaluate')
    args = parser.parse_args()

    with open(args.input, 'r') as file:
        results = json.load(file)

    extended_results, accuracy = evaluate_results(results, limit=args.limit)
    print(f"Accuracy: {accuracy:.4f}")

    output_dir = './'
    os.makedirs(output_dir, exist_ok=True)

    with open(os.path.join(output_dir, 'self_eval_majority.json'), 'w') as f:
        json.dump(extended_results, f, indent=4)

    metadata = {
        "Accuracy": accuracy,
    }

    with open(os.path.join(output_dir, 'metadata_majority.txt'), 'w') as f:
        json.dump(metadata, f, indent=4)

if __name__ == "__main__":
    main()

