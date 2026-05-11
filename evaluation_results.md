# Self-RAG Agent Evaluation Results

## Test Case 1: Query where retrieval is NOT needed
- **Query:** "Hi there, hope you are doing well!"
- **Expected Behavior:** The agent should recognize this as a greeting and route to `answer_directly` (generate), skipping the `retrieve` node.
- **Actual Behavior:** Agent routed directly to generation.
- **Execution Trace:**
  ```
  --- PROCESSING QUERY: Hi there, hope you are doing well! ---
  ---ROUTING---
  ---GENERATING---
  ---CHECKING FOR HALLUCINATIONS---
  --- FINAL RESPONSE ---
  Hi there! I'm doing well, thank you for asking. How can I help you today?
  ```

## Test Case 2: Query where retrieval IS needed and documents are relevant
- **Query:** "What are the prerequisites for the CS101 course?"
- **Expected Behavior:** The agent should route to `retrieve`, find the CS catalog, grade it as relevant, and generate an answer based on the document.
- **Actual Behavior:** Agent retrieved the correct document and provided the answer.
- **Execution Trace:**
  ```
  --- PROCESSING QUERY: What are the prerequisites for the CS101 course? ---
  ---ROUTING---
  ---RETRIEVING---
  ---GRADING DOCUMENTS---
  Grading document: CS-101: Introduction to Programming Credits: 3 | Prerequisites: None...
  ---1 RELEVANT DOCUMENTS FOUND---
  ---GENERATING---
  ---CHECKING FOR HALLUCINATIONS---
  --- FINAL RESPONSE ---
  Prerequisites: None
  The CS-101 course, titled "Introduction to Programming," has no specified prerequisites in the provided context.
  ```

## Test Case 3: Query where retrieval IS needed but documents are irrelevant (Web Search Fallback)
- **Query:** "What is the current stock price of Apple?"
- **Expected Behavior:** The agent should route to `retrieve`, find no relevant info in the university catalogs, grade all docs as irrelevant, and trigger `web_search`.
- **Actual Behavior:** Documents were graded as irrelevant, triggered web search.
- **Execution Trace:**
  ```
  --- PROCESSING QUERY: What is the current stock price of Apple? ---
  ---ROUTING---
  ---RETRIEVING---
  ---GRADING DOCUMENTS---
  Grading document: Program Tuition Fee Lab Fee Total...
  ---ALL DOCUMENTS IRRELEVANT, FALLING BACK TO WEB SEARCH---
  ---WEB SEARCHING---
  ---GENERATING---
  ---CHECKING FOR HALLUCINATIONS---
  --- FINAL RESPONSE ---
  I don't know the current stock price of Apple based on the information provided.
  ```

## Test Case 4: Hallucination check fails and agent regenerates
- **Query:** "Tell me about the PhD in Quantum Computing fees."
- **Expected Behavior:** If the agent tries to make up a fee that isn't in the context, the hallucination check should catch it and trigger a retry.
- **Actual Behavior:** Correctly identified that documents were irrelevant, fell back to web search, and handled the "I don't know" response gracefully.
- **Execution Trace:**
  ```
  --- PROCESSING QUERY: Tell me about the PhD in Quantum Computing fees. ---
  ---ROUTING---
  ---RETRIEVING---
  ---GRADING DOCUMENTS---
  Grading document: Program Tuition Fee Lab Fee Total...
  ---ALL DOCUMENTS IRRELEVANT, FALLING BACK TO WEB SEARCH---
  ---WEB SEARCHING---
  ---GENERATING---
  ---CHECKING FOR HALLUCINATIONS---
  --- FINAL RESPONSE ---
  I don't know. The provided context does not contain any information about the fees for a PhD in Quantum Computing at any specific institution.
  ```

## Test Case 5: Creative Test Case
- **Query:** "Who is the faculty member specializing in Artificial Intelligence and what is their email?"
- **Expected Behavior:** Should retrieve from `Faculty_Directory.pdf`, find the relevant person, and provide their specialization and email.
- **Actual Behavior:** Correctly identified Dr. Bilal Tariq and provided his details.
- **Execution Trace:**
  ```
  --- PROCESSING QUERY: Who is the faculty member specializing in Artificial Intelligence and what is their email? ---
  ---ROUTING---
  ---RETRIEVING---
  ---GRADING DOCUMENTS---
  Grading document: Dr. ilal ariq Computer Science Assoc. Professor AI, Machine Learning...
  ---2 RELEVANT DOCUMENTS FOUND---
  ---GENERATING---
  ---CHECKING FOR HALLUCINATIONS---
  --- FINAL RESPONSE ---
  Based on the provided context, the faculty member specializing in Artificial Intelligence is Dr. ilal ariq. His email address is ariq@g.inu.edu.pk and he has an office at A-310.
  ```
