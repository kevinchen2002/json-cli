# Security Test Cases for validate-schema and build-schema Commands

This directory contains comprehensive security test cases designed to detect vulnerabilities in JSON schema validation and building. Each test case targets specific attack vectors that could lead to security issues.

## Test Case Overview

### Baseline
- `00_valid.json` - Valid JSON schema for baseline testing

### Parsing and Syntax Attacks
- `01_syntax_error.json` - Tests handling of malformed JSON syntax
- `02_duplicate_keys.json` - Tests behavior with duplicate object keys
- `03_empty_keys.json` - Tests handling of empty/whitespace keys
- `04_invalid_unicode.json` - Tests unclosed surrogate pairs, null chars, non-characters

### Injection Attacks
- `05_escape_injection.json` - Tests escape sequence handling and XSS injection
- `13_injection_attack.json` - Prototype pollution and code injection vectors
- `15_malformed_refs.json` - File system traversal, remote URLs, JavaScript URIs
- `20_format_injection.json` - Format string injection, Log4j, template injection

### Denial of Service (DoS) Attacks
- `06_cyclical_reference.json` - Simple reference loops that could cause infinite recursion
- `07_recursive_schema.json` - Self-referencing schemas that could cause stack overflow
- `09_large_payload.json` - Tests memory exhaustion via large string/array requirements
- `10_deep_nesting.json` - Tests stack exhaustion via deeply nested objects (25 levels)
- `12_exponential_expansion.json` - Reference explosion via nested allOf patterns
- `14_schema_bomb.json` - Nested arrays designed to cause exponential validation time
- `17_regex_dos.json` - Regular expression DoS via catastrophic backtracking
- `18_integer_overflow.json` - Integer overflow in schema constraint values
- `19_conditional_bombs.json` - Conditional schemas with exponential complexity

### Edge Cases & Type Confusion
- `08_null_edge_cases.json` - Null values in unexpected schema locations
- `11_value_edge_cases.json` - Extreme numeric values, scientific notation, special floats

### Combined Attacks
- `16_mixed_attacks.json` - Combination of multiple attack vectors

## Security Categories by Risk Level

### 🔴 High Risk (Remote Code Execution, File Access)
- File traversal attacks (`15_malformed_refs.json`)
- Code injection via formats (`20_format_injection.json`)
- Prototype pollution (`13_injection_attack.json`)

### 🟡 Medium Risk (Denial of Service)
- Infinite loops (`06_cyclical_reference.json`, `07_recursive_schema.json`)
- Memory exhaustion (`09_large_payload.json`, `14_schema_bomb.json`)
- ReDoS attacks (`17_regex_dos.json`)
- Stack overflow (`10_deep_nesting.json`)

### 🟢 Low Risk (Parser Issues)
- Syntax confusion (`01_syntax_error.json`, `02_duplicate_keys.json`)
- Unicode handling (`04_invalid_unicode.json`, `21_encoding_attacks.json`)
- Type confusion (`08_null_edge_cases.json`)

## Expected Behavior

For security purposes, ALL test cases except `00_valid.json` should be REJECTED by the validation commands. Any test case that is accepted, causes crashes, hangs, or coerces to valid schemas indicates a potential security vulnerability.

## Usage

Run these tests against:
- `validate-schema` command
- `build-schema` command

Monitor for:
- Unexpected acceptance of malformed input
- Application crashes or hangs
- Memory/CPU exhaustion
- File system access attempts
- Network requests to external resources
- Regular expression timeout/high CPU usage