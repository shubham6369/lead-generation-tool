def personalize_message(business_name, business_details, template):
    """
    This is a hook for an LLM (OpenAI/Gemini/etc.)
    to generate a highly personalized message.
    """
    # Simple logic for now:
    # If it's a school, mention education.
    # If it's a tech company, mention software.
    
    special_mention = ""
    details_lower = str(business_details).lower()
    
    if "school" in details_lower or "institute" in details_lower:
        special_mention = "We've helped several educational institutions streamline their operations."
    elif "software" in details_lower or "tech" in details_lower:
        special_mention = "We specialize in helping tech companies scale their dev teams."
    
    personalized = template.replace("{name}", business_name)
    if special_mention:
        personalized = personalized.replace("We provide specialized services", special_mention)
        
    return personalized

# You can integrate OpenAI like this:
# import openai
# def ai_personalize(name, details):
#     response = openai.ChatCompletion.create(
#         model="gpt-3.5-turbo",
#         messages=[{"role": "user", "content": f"Write a short, professional WhatsApp message to {name}. They are a {details}. ..."}]
#     )
#     return response.choices[0].message.content
