

BloomWise- Steps to obtain the results of Table 1

1) To generate solutions for a specific dataset and model, run: python3 bloom_generation.py --file_path "/path/to/the/file/containing/the/dataset"

The model and output file name are hardcoded in the script.

2) To obtain the convergence results corresponding to the solutions generated via step 1, run: python3 convergence.py --input "results.json" (the input is the file containing the generated solutions from step 1)

The output file name is hardcoded.

3) To obtain the majority voting results corresponding to the solutions generated via step 1, run: python3 majority.py --input "results.json" (the input is the file containing the generated solutions from step 1)

The output file name is hardcoded.

-We are using LITELLM proxy. Before running the scripts, please set the following environment variables: LITELLM_API_KEY and LITELLM_BASE_URL.

