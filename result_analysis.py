from pathlib import Path
from pandas import DataFrame

# This script can generate a CSV from any plaintext marksheet
# that has records in the format
# ------------------------------------------------------------------------------------------------------------------------------------------------------
# ROLL_NO  SEX NAME <ANY SUBJECT DELIMITER (SEE BELOW)> --------------------SUBJECTS-------------------
#                                                       SUB     SUB     SUB     SUB     SUB     SUB
#                                                       MKS GR  MKS GR  MKS GR  MKS GR  MKS GR  MKS GR
# ------------------------------------------------------------------------------------------------------------------------------------------------------

class Configuration:
	## I/O Configuration
	source_directory = Path(__file__).parent
	input_file = source_directory / "marks.txt"
	output_file = source_directory / "marks.csv"
	
	## CSV Configuration
	subject_delimiter=(" " * 6)
	maximum_marks = {
		# By default it is assumed
		# that every subject has
		# 100 maximum marks, you can change it
		# by setting other values here
		# in format
		# "SUBJECT_CODE": 50
		# ex. "078": 50
	}
	# Decimal precision in calculated percentage
	percentage_max_decimal_precision = 2

	# Constants (no need to change)
	stack = (
		input_file
		.read_text()
		.splitlines()
	)
	data = DataFrame()

	@classmethod
	@property
	def stack_ready(cls):
		if not cfg.stack[0]: # Top record is empty
			return False

		# The stack is `ready` for parsing a student
		# when the top record is a student
		# for this we check for the presence of roll_no.
		return (
			cfg.stack[0]
			.split(maxsplit=1)[0]
			.isdigit()
		)
		
cfg = Configuration # Shorthand

def unpack_record(r: str, sep: str | None = None) -> list[str]:
	# Normalises and converts a given record to list of values
	return [
		v.strip() for 
		v in r.split(sep=sep)
		if v.strip()
	]

def parse_student() -> None:
	std_keys = unpack_record(cfg.stack.pop(0), sep=cfg.subject_delimiter)
	std_values = unpack_record(cfg.stack.pop(0))

	roll_no, _name = unpack_record(std_keys[0], sep=" " * 2)
	name = _name[2:] # Gender is ignored.

	subjects = unpack_record(std_keys[1])

	marks = [
		float(v) for v
		in std_values
		if v.isdigit()
	]
	grades = [
		v for v
		in std_values
		if not v.isdigit()
	]
	results = {
		subject: (marks[idx], grades[idx])
		for idx, subject in enumerate(subjects)
	}

	print(f"parse_student: ({roll_no}) {name} {subjects}")
	print("parse_student: ", results)

	## Fixed Columns
	# These columns are kept first
	# since they are GUARANTEED,
	# putting them after generated columns
	# can mess up the order.
	cfg.data.index.name = "ROLL_NO"
	cfg.data.loc[roll_no, "NAME"] = name
	cfg.data.loc[roll_no, "TOTAL MARKS"] = sum(marks)

	maximum_marks = 0
	for subject in subjects:
		maximum_marks += cfg.maximum_marks.get(subject, 100)

	cfg.data.loc[roll_no, "PERCENTAGE"] = round(
		sum(marks) / maximum_marks * 100,
		cfg.percentage_max_decimal_precision
	)

	## Generated Columns (Subjects)
	for subject, result in results.items():
		cfg.data.loc[roll_no, "SUBJECT_" + subject] = result[0]
		cfg.data.loc[roll_no, "SUBJECT_" + subject + "_GRADE"] = result[1]

def try_parse_student() -> None:
	# Tries to parse the top record on the stack	
	if cfg.stack_ready:
		return parse_student()
	
	cfg.stack.pop(0)

def main() -> None:
	while cfg.stack: # Keep trying until the stack is exhausted
		try_parse_student()
	
	contents = cfg.data.to_csv()
	cfg.output_file.write_text(contents)
	
if __name__ == "__main__":
	main()