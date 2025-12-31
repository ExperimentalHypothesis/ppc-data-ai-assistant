"""
Operation are functions:
	•	imperative
	•	side-effecting
	•	IO-bound
	•	non-evented
	•	reusable
	•	testable in isolation
	•	not decision-making

They answer questions like:
	•	“Fetch X”
	•	“Call Y”
	•	“Read Z”

They do not:
	•	decide when to run
	•	mutate global state
	•	emit domain events
"""