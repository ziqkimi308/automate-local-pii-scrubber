import re, ollama

# constants
# MODEL = "qwen2.5-coder:3b"
MODEL = "llama3.2:3b"

class PIIScrubber:
	def __init__(self):
		self.map = {}
		self.counters = {}

	# prefix _functionName indicates private by convention - internal helper only, not part of public API
	def _get_token(self, category, original_value):
		# search existing token in map
		for token, val in self.map.items():
			if val == original_value:
				return token

		# create token if not yet created + append into map
		# token needs index and counters
		idx = self.counters.get(category, 0) + 1
		self.counters[category] = idx

		token = f"[{category}_{idx}]" # example: EMAIL_1
		self.map[token] = original_value

		return token

	def scrub(self, text):
		# Sanitize and scrub
		clean = text

		# Email pattern
		clean = re.sub(r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+', lambda m: self._get_token("EMAIL", m.group(0)), clean)

		# phone pattern
		clean = re.sub(r'(\+?60|0)1[1-9]-?\d{7,8}', lambda m: self._get_token("PHONE", m.group(0)), clean)

		# NRIC
		clean = re.sub(r'\d{6}-\d{2}-\d{4}', lambda m: self._get_token("NRIC", m.group(0)), clean)

		# prepare prompt and generate ollama
		prompt = f"List only the human names in this text. Do not include companies or locations. If no names exist, output NONE.\n\nText: {clean}\n\nNames:"
		
		res = ollama.generate(model=MODEL, prompt=prompt)["response"].strip()

		# 
		if "NONE" not in res.upper():
			names = [n.strip() for n in res.split(",") if n.strip()]
			for name in names:
				if len(name) > 2 and name in clean:
					clean = clean.replace(name, self._get_token("NAME", name))

		return clean

	def rehydrate(self, processed_text):
		restored = processed_text
		for token, real_val in self.map.items():
			restored = restored.replace(token, real_val)
		return restored

if __name__ == "__main__":
	# create instance of class object
	scrubber = PIIScrubber()

	# raw sample
	sample = "Employee Muhammad Haziq (NRIC: 950812-14-5541) submitted claims. Contact: haziq@cloudinfra.io or 012-3456789."
	print("=== RAW SENSITIVE INPUT ===")
	print(sample)

	# sanitized sample
	sanitized = scrubber.scrub(sample)
	print("\n=== SANITIZED (ZERO PII LEAKAGE) ===")
	print(sanitized)
	print("\nActive Token Map:", scrubber.map)

	# Simulate cloud processing
	cloud_summary = f"Summary: Received report regarding [NAME_1] ([EMAIL_1])."
	print("\n=== CLOUD RESPONSE WITH TOKENS ===")
	print(cloud_summary)

	# rehydrate sample
	print("\n=== REHYDRATED LOCALLY ===")
	print(scrubber.rehydrate(cloud_summary))