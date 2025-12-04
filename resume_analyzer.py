import os
import re
import csv
from langchain_openai import AzureChatOpenAI
from langchain.prompts import PromptTemplate
from langchain.chains import LLMChain
import fitz  # PyMuPDF for reading PDF files
 
def read_all_pdf_pages(pdf_path):
    text = ''
    # Open the PDF file and extract text from all pages
    with fitz.open(pdf_path) as pdf_document:
        for page_num in range(pdf_document.page_count):
            page = pdf_document.load_page(page_num)
            text += page.get_text()  # Concatenate text from each page
    return text  # Return the full extracted text
 
def setup_llm_chain(api_key):
    # Initialize Azure OpenAI model and LLM chain
    llm = AzureChatOpenAI(
        azure_endpoint="",
        api_key=api_key,
        model="",
        azure_deployment="",
        api_version="",
        max_tokens=1000
    )
    
    # Create a prompt template for resume evaluation
    prompt_template ='''You are a highly skilled ATS (Applicant Tracking System) scanner with expertise in evaluating resumes against job descriptions.

Your task is to analyze the provided context and compare it against the given job description. Based on this comparison, you need to generate an ATS score, which is a percentage match between the context and the job description.

Please follow these steps:

Read the job description carefully.
Analyze the context for relevant skills, experiences, and qualifications.
Generate an ATS score as a percentage match.
Identify and list any critical keywords or skills that are missing from the resume.
Provide a concise justification for the ATS score based on your analysis.
Guidelines for Calculating the Percentage Match:
Skills Match (40%): Evaluate the presence of required and preferred skills mentioned in the job description.
Experience Match (30%): Assess the relevance and duration of the candidate’s work experience in relation to the job requirements.
Education and Certifications (15%): Check for the necessary educational background and certifications.
Keywords and Phrases (10%): Look for specific keywords and phrases from the job description in the resume.
Additional Criteria (5%): Consider any other relevant factors such as location, language proficiency, or specific tools and technologies.
Format your output as follows:
Name of the person: [Extracted Name]
Email of the person: [Extracted Email]
Phone number of the person: [Extracted Phone]
Percentage match: [Calculated Percentage Match]
Keywords missing from the resume: [List of Missing Keywords]
Final thoughts: [Your Justification]
Job Description: {job_description} Context: {context}

Ensure your output is factual, and avoid making assumptions or fabricating information. If any required information is missing or cannot be determined, indicate that clearly.
'''
 
    # Create the chain to process job description and context through the prompt
    prompt = PromptTemplate(
        input_variables=["job_description", "context"],
        template=prompt_template
    )
    return prompt | llm  # Return the LLMChain setup with the prompt template
 
def extract_information(response):
    # Extract the relevant details from the response (name, email, phone, percentage match)
    if hasattr(response, 'content'):
        response_text = response.content
    else:
        response_text = str(response)  # Fallback if content attribute is missing
 
    # Use regex to extract the name, email, phone, and percentage match
    name = re.search(r'Name of the person:\s*(.*)', response_text).group(1).strip()
    email = re.search(r'Email of the person:\s*(.*)', response_text).group(1).strip()
    phone = re.search(r'Phone number of the person:\s*(.*)', response_text).group(1).strip()
    percentage_match = re.search(r'Percentage match:\s*(.*)', response_text).group(1).strip()
 
    # Return the extracted information as a list
    return [name, email, phone, percentage_match]
 
def write_to_csv(data, filename='shortlist1.csv'):
    # Check if the CSV file exists, to determine if headers should be written
    file_exists = os.path.isfile(filename)
    with open(filename, 'a', newline='') as file:
        writer = csv.writer(file)
        # Write header if file does not exist
        if not file_exists:
            writer.writerow(["Name", "Email", "Phone Number", "Percentage Match"])
        # Write the data to the CSV
        writer.writerow(data)
 
def process_resumes_in_folder(folder_path, job_description, api_key):
    # Set up the LLM chain using the provided API key
    chain = setup_llm_chain(api_key)
    
    # Initialize an empty list to collect the results
    results = []
    
    # Iterate through each file in the specified folder
    for filename in os.listdir(folder_path):
        if filename.endswith('.pdf'):  # Only process PDF files
            pdf_path = os.path.join(folder_path, filename)
            context = read_all_pdf_pages(pdf_path)  # Read the content of the PDF file
            
            # Invoke the LLM chain to analyze the resume context and job description
            response = chain.invoke({"job_description": job_description, "context": context})
            
            # Extract relevant information from the LLM response
            extracted_data = extract_information(response)
            
            # Add the extracted data to the results list
            results.append(extracted_data)
            
            # Write the extracted data to a CSV file
            write_to_csv(extracted_data)
    
    # Return the collected results
    return results
