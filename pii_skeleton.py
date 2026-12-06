import re

# constants
text = "Please invoice Ahmad at ahmad.test@example.com or call +6012-3456789."
# text = "Email a@x.com or b@y.com. Call 012-3456789 or 019-8887777."

"""
The limitation is hardcoded keys ie [EMAIL_1]/[PHONE_1].
So the 2nd and plus values are lost on rehydrate.
"""

mapping = {}
def mask_pii(raw):
	# append mapping obj with email and phone
	def replace_email(match):
		email = match.group(0)
		mapping.setdefault("[EMAIL_1]", email) # setdefault return value, so we need to return the key ourselves
		return "[EMAIL_1]"
	def replace_phone(match):
		phone = match.group(0)
		mapping.setdefault("[PHONE_1]", phone)
		return "[PHONE_1]"

	# email & phone regex substitution
	after_email = re.sub(r'[\w\.-]+@[\w\.-]+\.\w+', replace_email, raw)
	after_phone = re.sub(r'\+?\d{2,4}-?\d{6,8}', replace_phone, after_email)

	return after_phone

def rehydrate(masked):
	result = masked
	for placeholder, original in mapping.items():
		result = result.replace(placeholder, original)
	return result

sanitized = mask_pii(text)
print(f"Sanitized (Safe for Cloud):\n{sanitized}\n")
print(f"Mapping Dictionary: {mapping}\n")
print(f"Rehydrated (Back to Original):\n{rehydrate(sanitized)}")
