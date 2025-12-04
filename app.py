import streamlit as st
import os
from attachment_downloader import download_pdfs
from resume_analyzer import process_resumes_in_folder
from email_service import send_mails, search_mails
from pathlib import Path

# Set up Streamlit interface
st.title("AI Hire Assistant")
api_key = ""

# Set up environment variables for Azure OpenAI
os.environ["AZURE_OPENAI_ENDPOINT"] = ""
os.environ["AZURE_OPENAI_API_KEY"] = ""

# User inputs for Gmail credentials and job description
email_user = st.text_input("Gmail Address")  # User input for Gmail address
email_pass = st.text_input(
    "Gmail Password", type="password"
)  # User input for Gmail password (hidden text)
job_description = st.text_area("Job Description")  # Text area for job description input
folder_path = r"C:/HR/Resumes"  # Directory to save resumes
# Create the folder if it doesn't exist
Path(folder_path).mkdir(parents=True, exist_ok=True)

# Step 1: Download PDFs of resumes
if st.button("Download Resumes"):
    if email_user and email_pass:  # Check if Gmail credentials are provided
        # Download resumes from the inbox using the provided Gmail credentials
        downloaded_files, n = download_pdfs(folder_path, email_user, email_pass)
        st.success("Resumes downloaded successfully!")  # Success message

        # Display the number of emails processed in the last 24 hours
        st.write(
            f"From last 24 hours, you have {n} mails related to job applications: "
        )
        for message in downloaded_files:
            st.write(message)  # Display the names of the downloaded files
    else:
        st.error(
            "Please provide your Gmail credentials."
        )  # Error message if credentials are missing

# Step 2: Process Resumes based on job description
if st.button("Process Resumes"):
    if job_description:  # Check if a job description is provided
        # Process the resumes in the folder and calculate percentage match based on job description
        results = process_resumes_in_folder(folder_path, job_description, api_key)
        st.success("Resumes processed and results saved to CSV!")  # Success message

        # Display the results (candidates' details)
        st.write("### CANDIDATES RESULTS: ")
        for data in results:
            name, email, phone, percentage_match = data
            st.write(
                f"**Name:** {name}, **Email:** {email}, **Percentage Match:** {percentage_match}"
            )
    else:
        st.error(
            "Please provide a job description."
        )  # Error message if job description is missing

# Step 3: Send Emails to shortlisted and rejected candidates
if st.button("Send Emails"):
    shortlisted, rejected = (
        send_mails()
    )  # Call function to send emails to shortlisted and rejected candidates
    st.success("Emails sent to shortlisted candidates!")  # Success message

    # Display summary of results
    total_candidates = len(shortlisted) + len(rejected)
    shortlisted_count = len(shortlisted)
    rejected_count = len(rejected)

    st.write(
        f"Out of {total_candidates} candidates, {shortlisted_count} are shortlisted and {rejected_count} got rejected."
    )  # Summary message

    # Display shortlisted candidates
    st.write("### Shortlisted Candidates")
    for candidate in shortlisted:
        name = candidate[0]  # Adjust index based on your CSV structure
        email = candidate[1]
        st.write(f"**Name:** {name}, **Email:** {email}")

    # Display rejected candidates
    st.write("### Rejected Candidates")
    for candidate in rejected:
        name = candidate[0]  # Adjust index based on your CSV structure
        email = candidate[1]
        st.write(f"**Name:** {name}, **Email:** {email}")

# Step 4: Retrieve Emails based on user query
st.write("### Search for the mails: ")
query = st.text_input("Enter your query: ")  # User input for search query

# Button to trigger email retrieval based on the query
if st.button("Retrieve Email"):
    if query:  # Check if the query is provided
        emails = search_mails(
            query
        )  # Call the function to search for emails based on the query
        if emails:  # If emails are found
            st.write("### Retrieved Emails:")
            st.text(emails)  # Display the retrieved emails
        else:
            st.error(
                "No emails found or an error occurred."
            )  # Error message if no emails are found
    else:
        st.error(
            "Please enter a query to search for emails."
        )  # Error message if the query is missing
