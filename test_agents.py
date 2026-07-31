from agents.coordinator import InterviewCoordinator

coordinator = InterviewCoordinator(total_questions=5)

# Print the schedule
print("Interview Schedule:", coordinator.schedule)

# Let's mock a candidate profile
candidate_profile = {
    "name": "John W. Smith",
    "summary": "Four years experience in early childhood development...",
    "education": ["BS in Early Childhood Development - University of Arkansas"],
    "experience": ["Counseling Supervisor - The Wesley Center"],
    "skills": ["Communication", "Leadership", "Database management"],
    "projects": []
}

job_desc = "Junior Database Administrator to manage client databases, organize documentation, and coordinate team deliverables."

# Run through the sequence
transcript = []
last_user_answer = ""

for idx in range(3): # Let's test first 3 turns
    agent = coordinator.get_active_agent(idx)
    instruction = coordinator.generate_turn_instruction(idx, 5, last_user_answer)
    
    # Retrieved question for turn (Turn 0 has none, Turn 1 has database/tech, Turn 2 has behavioral/hr)
    retrieved = ""
    if idx == 1:
        retrieved = "What are database indexes? How do they speed up read queries?"
    elif idx == 2:
        retrieved = "Tell me about a time when you faced a conflict with a teammate. How did you resolve it?"
        
    print(f"\n--- Turn {idx} | Active Agent: {agent.name} ({agent.role}) ---")
    print(f"Instruction: {instruction}")
    print(f"Retrieved: {retrieved}")
    
    response = agent.generate_response(
        candidate_profile=candidate_profile,
        job_description=job_desc,
        retrieved_question=retrieved,
        transcript=transcript,
        instruction=instruction
    )
    
    print(f"Agent Response: {response}")
    transcript.append({"speaker": agent.name, "text": response})
    
    # Mock user response
    if idx == 0:
        last_user_answer = "Hi, I am John. I have worked in managing database records and supervising counselors. I'm excited about this DBA role."
    elif idx == 1:
        last_user_answer = "Indexes make reads faster by creating a quick lookup tree, but they slow down writes because the index needs updating."
    
    transcript.append({"speaker": "Candidate", "text": last_user_answer})
