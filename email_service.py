import os
import csv
from langchain_community.agent_toolkits import GmailToolkit
from langchain import hub
from langgraph.prebuilt import create_react_agent
from langchain.agents import initialize_agent, AgentType
from langchain_openai import AzureChatOpenAI
from langchain_community.tools.gmail.utils import (
    build_resource_service,
    get_gmail_credentials,
)

# Retrieve Gmail credentials for authentication
credentials = get_gmail_credentials(
        token_file="token.json",
        scopes=["https://mail.google.com/"],
        client_secrets_file="credentials.json",
    )

# Build the resource service for Gmail API interaction
api_resource = build_resource_service(credentials=credentials)

# Initialize GmailToolkit with the service resource
toolkit = GmailToolkit(api_resource=api_resource)

# Get the available tools from the GmailToolkit (e.g., sending, searching mails)
tools = toolkit.get_tools()

# Set up the LLM (AzureChatOpenAI) for communication
llm = AzureChatOpenAI(
        azure_endpoint="",
        api_key="",
        model="",
        azure_deployment="",
        api_version=""
)

# Function to send emails based on shortlisted and rejected candidates
def send_mails(shortlist_filename='shortlist1.csv'):
    
    # Create the agent executor using the LLM and available tools
    agent_executor = create_react_agent(llm, tools)

    shortlisted_candidates = []  # List to hold shortlisted candidates
    rejected_candidates = []  # List to hold rejected candidates

    # Read shortlisted candidates from CSV file
    with open(shortlist_filename, mode='r') as file:
        reader = csv.reader(file)
        header = next(reader)  # Skip header row
        email_index = header.index("Email")  # Find email column index
        match_index = header.index("Percentage Match")  # Find percentage match column index

        # Iterate over the rows in the CSV file
        for row in reader:
            email_id = row[email_index]  # Extract email
            percentage_match = float(row[match_index].replace('%', ''))  # Convert percentage match to float

            # If percentage match is >= 85%, the candidate is shortlisted
            if percentage_match >= 85:
                example_query = f'''Send an email to {email_id} informing them that they have been shortlisted for the interview. 
                Please ensure the email is structured in the following way: 
                1. Begin with a warm greeting as candidate.
                2. Confirm her selection for an interview with Sonic Solutions Company.
                3. Request her availability to schedule the interview.
                4. Conclude with best regards from Sonic Solutions Company.
                Make sure to format the email into at least two distinct paragraphs. Directly send it, don't ask for review.
                '''

                # Use the agent to generate the email content in stream mode
                events = agent_executor.stream(
                    {"messages": [("user", example_query)]},
                    stream_mode="values",
                )

                # Print the generated email content from the agent
                for event in events:
                    print(event["messages"][-1])

                shortlisted_candidates.append(row)  # Collect shortlisted candidates

            # If percentage match is < 85%, the candidate is rejected
            else:
                rejection_query = f'Draft an email to {email_id} informing them that they have not been shortlisted for the interview. Politely inform them that they have not been selected for the interview at Sonic Solutions Company.'

                # Use the agent to generate the rejection email in stream mode
                events = agent_executor.stream(
                    {"messages": [("user", rejection_query)]},
                    stream_mode="values",
                )

                # Print the generated rejection email content
                for event in events:
                    print(event["messages"][-1])

                rejected_candidates.append(row)  # Collect rejected candidates

    # Return the lists of shortlisted and rejected candidates
    return shortlisted_candidates, rejected_candidates

# Function to search for specific emails in Gmail based on a query
def search_mails(query):
    try:
        # Initialize the agent with tools to search for emails
        agent = initialize_agent(
            tools=toolkit.get_tools(),
            llm=llm,
            agent=AgentType.STRUCTURED_CHAT_ZERO_SHOT_REACT_DESCRIPTION,
        )
        # Run the agent to search for the email related to the query
        res = agent.run(f"Search for mail related to {query}. I would like to see the full content of the mail.")
        return res  # Return the search result

    # In case of an error, return the exception message
    except Exception as e:
        return e
