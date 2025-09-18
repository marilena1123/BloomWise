import json
import argparse
import re
import openai
import os

def evaluate_results_convergence(results, limit=1319):
    total_problems = len(results) if limit is None else min(len(results), limit)
    correct_count = 0
    extended_results = []

    for index, problem_data in enumerate(results[:total_problems]):
        problem = problem_data["problem"]
        correct_answer = problem_data["correct_answer"]
        attempts_data = []
        convergence_solution = None

        previous_solution = None

        for i, attempt in enumerate(problem_data["attempts"]):
            model_output_text = attempt["model_output_text"]
            model_solution_number = attempt["model_solution_number"]
            bloom_stage = attempt['bloom_stage']

            attempts_data.append({
                "bloom_stage": bloom_stage,
                "model_output_text": model_output_text,
                "model_solution_number": model_solution_number,
            })

            if previous_solution is not None and model_solution_number == previous_solution:
                convergence_solution = model_solution_number
                break  # Exit on first convergence

            previous_solution = model_solution_number

        # If no convergence occurred, take the last attempt's solution
        if convergence_solution is None:
            convergence_solution = attempts_data[-1]["model_solution_number"]

        # Check correctness
        problem_correctly_solved = (convergence_solution == correct_answer)
        if problem_correctly_solved:
            correct_count += 1

        extended_results.append({
            "problem": problem,
            "correct_answer": correct_answer,
            "attempts": attempts_data,
            "convergence_solution": convergence_solution,
            "problem_correctly_solved": problem_correctly_solved
        })

        print(f"Processing problem {index + 1}/{total_problems}")

    accuracy = correct_count / total_problems if total_problems > 0 else 0
    return extended_results, accuracy

def main():
    parser = argparse.ArgumentParser(description="Evaluate convergence of model results")
    parser.add_argument('--input', type=str, required=True, help='Path to input JSON file')
    parser.add_argument('--limit', type=int, default=1319, help='Limit on number of problems to evaluate')
    args = parser.parse_args()

    # Load results from JSON
    with open(args.input, 'r') as file:
        results = json.load(file)

    extended_results, accuracy = evaluate_results_convergence(results, limit=args.limit)
    print(f"Accuracy: {accuracy:.4f}")

    output_dir = './'
    os.makedirs(output_dir, exist_ok=True)

    # Save the extended results
    with open(os.path.join(output_dir, 'self_eval_convergence.json'), 'w') as f:
        json.dump(extended_results, f, indent=4)

    # Save metadata
    metadata = {
        "Accuracy": accuracy,
    }

    with open(os.path.join(output_dir, 'metadata_convergence.txt'), 'w') as f:
        json.dump(metadata, f, indent=4)

if __name__ == "__main__":
    main()

