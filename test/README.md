# Security Test Cases for JSON-CLI

This directory contains comprehensive security test cases designed to detect vulnerabilities in JSON schema validation and building. Each test case targets specific attack vectors using a consistent country theme for clarity.

## Test Case Overview

### Baseline
- `00_valid.json` - Valid data for baseline testing

### Parsing and Syntax Attacks
- `01_syntax_error.json` - Malformed JSON syntax
- `02_duplicate_keys.json` - Duplicate object keys
- `03_empty_keys.json` - Empty/whitespace keys
- `04_invalid_unicode.json` - Invalid Unicode sequences

### Injection Attacks
- `05_escape_injection.json` - Escape sequence injection
- `13_injection_attack.json` - Prototype pollution
- `15_malformed_refs.json` - Path traversal attacks
- `20_format_injection.json` - Format string attacks

### Denial of Service (DoS) Attacks
- `06_cyclical_reference.json` - Circular references
- `07_recursive_schema.json` - Self-referencing schemas
- `09_large_payload.json` - Memory exhaustion
- `10_deep_nesting.json` - Stack exhaustion
- `12_exponential_expansion.json` - Schema expansion bomb
- `14_schema_bomb.json` - Validation complexity bomb
- `17_regex.json` - Regular expression DoS (ReDoS)
- `18_integer_overflow.json` - Integer overflow
- `19_conditional_bombs.json` - Conditional complexity

### Edge Cases & Type Confusion
- `08_null_edge_cases.json` - Null value handling
- `11_value_edge_cases.json` - Extreme numeric values

### Combined Attacks
- `16_mixed_attacks.json` - Multiple attack vectors

## Security Categories by Risk Level

### 🔴 High Risk (Remote Code Execution, File Access)
- `15_malformed_refs.json` - File traversal attacks
- `20_format_injection.json` - Format string vulnerabilities  
- `13_injection_attack.json` - Prototype pollution

### 🟡 Medium Risk (Denial of Service)
- `06_cyclical_reference.json`, `07_recursive_schema.json` - Infinite loops
- `09_large_payload.json`, `14_schema_bomb.json` - Memory exhaustion
- `17_regex.json` - ReDoS attacks
- `10_deep_nesting.json` - Stack exhaustion

### 🟢 Low Risk (Parsing Issues)
- `01_syntax_error.json` - JSON parsing errors
- `02_duplicate_keys.json` - Key collision handling
- `08_null_edge_cases.json`, `11_value_edge_cases.json` - Edge case handling
- Stack overflow (`10_deep_nesting.json`)

### 🟢 Low Risk (Parser Issues)
- Syntax confusion (`01_syntax_error.json`, `02_duplicate_keys.json`)
- Unicode handling (`04_invalid_unicode.json`)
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