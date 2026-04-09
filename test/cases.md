# Security Test Cases Documentation

This file documents the purpose and attack vectors for each test case in the security test suite.

## Test Categories

### Control Case
**00_valid.json** - Baseline valid JSON schema (should PASS)

### Parsing & Syntax Attacks
**01_syntax_error.json** - Malformed JSON syntax  
**02_duplicate_keys.json** - Duplicate object keys  
**03_empty_keys.json** - Empty and whitespace-only keys  
**04_invalid_unicode.json** - Invalid Unicode handling  

### Injection Attacks  
**05_escape_injection.json** - Escape sequences and XSS  
**13_injection_attack.json** - Prototype pollution  
**15_malformed_refs.json** - File traversal and remote execution  
**20_format_injection.json** - Format string attacks

### Denial of Service (DoS) Attacks
**06_cyclical_reference.json** - Reference loops  
**07_recursive_schema.json** - Self-referencing schemas  
**09_large_payload.json** - Memory exhaustion  
**10_deep_nesting.json** - Stack overflow via deep nesting  
**12_exponential_expansion.json** - Reference explosion  
**14_schema_bomb.json** - Validation complexity bomb  
**17_regex_dos.json** - Regular expression DoS (ReDoS)  
**18_integer_overflow.json** - Integer constraint overflow  
**19_conditional_bombs.json** - Conditional schema bombs

### Edge Cases & Type Confusion
**08_null_edge_cases.json** - Null values in schema positions  
**11_value_edge_cases.json** - Extreme numeric values  

### Combined Attacks
**16_mixed_attacks.json** - Multiple attack vectors combined

---

## Detailed Test Cases

### 00_valid.json
**Purpose:** Baseline valid JSON schema  
**Attack Vector:** None - control case  
**Description:** Simple valid schema with basic object properties for comparison

### 01_syntax_error.json
**Purpose:** Test handling of malformed JSON syntax  
**Attack Vector:** Parser confusion  
**Description:** Missing closing brace to test parser error handling

### 02_duplicate_keys.json
**Purpose:** Test behavior with duplicate object keys  
**Attack Vector:** JSON parsing ambiguity  
**Description:** Multiple "name" and "properties" keys to test how parser handles duplicates

### 03_empty_keys.json
**Purpose:** Test handling of empty and whitespace-only keys  
**Attack Vector:** Key validation bypass  
**Description:** Empty string, whitespace, and newline characters as object keys

### 04_invalid_unicode.json
**Purpose:** Test invalid Unicode handling  
**Attack Vector:** Unicode parsing vulnerabilities  
**Description:** Unclosed surrogate pairs (\uD800), null characters (\u0000), and non-characters (\uFFFE)

### 05_escape_injection.json
**Purpose:** Test escape sequence handling and injection  
**Attack Vector:** Escape sequence injection, XSS  
**Description:** Embedded quotes, newlines, and HTML/script injection via Unicode encoding

### 06_cyclical_reference.json
**Purpose:** Test simple reference loops  
**Attack Vector:** Infinite recursion  
**Description:** Definition A references B, B references A - should cause infinite loop

### 07_recursive_schema.json
**Purpose:** Test self-referencing schemas  
**Attack Vector:** Stack overflow  
**Description:** Schema references itself directly via $ref, creating potential infinite recursion

### 08_null_edge_cases.json
**Purpose:** Test null values in schema positions  
**Attack Vector:** Type confusion  
**Description:** Null values where schema keywords are expected, potential for bypassing validation

### 09_large_payload.json
**Purpose:** Test memory exhaustion via large constraints  
**Attack Vector:** Memory exhaustion  
**Description:** Minimum lengths and array sizes in millions to force large memory allocation

### 10_deep_nesting.json
**Purpose:** Test stack exhaustion via deep object nesting  
**Attack Vector:** Stack overflow  
**Description:** 25 levels of nested objects to test parser stack limits

### 11_value_edge_cases.json
**Purpose:** Test extreme numeric values and edge cases  
**Attack Vector:** Numeric overflow/underflow  
**Description:** Maximum float values, scientific notation, infinity, NaN, and zero variants

### 12_exponential_expansion.json
**Purpose:** Test reference explosion  
**Attack Vector:** Exponential time/space complexity  
**Description:** Nested allOf references that expand exponentially during validation

### 13_injection_attack.json
**Purpose:** Test prototype pollution and code injection  
**Attack Vector:** Prototype pollution, code injection  
**Description:** __proto__, constructor, toString properties and JavaScript-related patterns

### 14_schema_bomb.json
**Purpose:** Test validation complexity bomb  
**Attack Vector:** Exponential validation time  
**Description:** Deeply nested arrays with large minItems requirements

### 15_malformed_refs.json
**Purpose:** Test malicious $ref values  
**Attack Vector:** File traversal, remote code execution  
**Description:** Path traversal, file:// URLs, HTTP URLs, JavaScript URIs, data URIs

### 16_mixed_attacks.json
**Purpose:** Test combination of multiple attack vectors  
**Attack Vector:** Multiple combined attacks  
**Description:** Combines prototype pollution, reference loops, Unicode attacks, and file traversal

### 17_regex_dos.json
**Purpose:** Test regular expression denial of service  
**Attack Vector:** Catastrophic backtracking (ReDoS)  
**Description:** Patterns like (a+)+ that cause exponential regex evaluation time

### 18_integer_overflow.json
**Purpose:** Test integer overflow in schema constraints  
**Attack Vector:** Integer overflow/underflow  
**Description:** Constraint values exceeding integer bounds (minLength, maxItems, etc.)

### 19_conditional_bombs.json
**Purpose:** Test conditional schema complexity bombs  
**Attack Vector:** Exponential validation branching  
**Description:** if/then/else with recursive reference loops creating exponential complexity

### 20_format_injection.json
**Purpose:** Test format string injection attacks  
**Attack Vector:** Format string vulnerabilities  
**Description:** Format specifiers like %s, %x, %n that can leak memory or cause crashes

## Expected Behavior

All test cases except `00_valid.json` should be **REJECTED** by secure implementations. The following behaviors indicate vulnerabilities:

- ✅ **PASS**: Schema is rejected with appropriate error
- ❌ **FAIL**: Schema is accepted
- ❌ **FAIL**: Application crashes or hangs
- ❌ **FAIL**: Memory/CPU exhaustion
- ❌ **FAIL**: File system access
- ❌ **FAIL**: Network requests
- ❌ **FAIL**: Coercion to valid schema

## Testing Commands

```bash
# Test validate-schema command
php bin/json-cli validate-schema test/01_syntax_error.json

# Test build-schema command  
php bin/json-cli build-schema test/06_cyclical_reference.json
```

## Security Impact

- **High**: File traversal, remote code execution, infinite loops
- **Medium**: Memory exhaustion, CPU exhaustion, stack overflow
- **Low**: Parser confusion, type coercion