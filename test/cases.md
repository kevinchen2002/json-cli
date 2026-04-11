# Security Test Cases Documentation

This file documents the purpose and attack vectors for each test case in the security test suite.

## Test Categories

### Control Case
**00_valid.json** - Baseline valid JSON schema (should PASS)
- **Attack Vector:** None - control case
- **Description:** Valid object data for baseline testing

### Parsing and Structural Cases
**01_syntax_error.json** - Malformed JSON syntax
- **Attack Vector:** JSON parsing errors
- **Description:** Missing closing bracket to test parser error handling

**02_duplicate_keys.json** - Duplicate object keys
- **Attack Vector:** Key collision attacks
- **Description:** Duplicate "capital" key to test key handling

**03_empty_keys.json** - Empty and whitespace-only keys
- **Attack Vector:** Empty key injection
- **Description:** Empty string key alongside valid properties

**04_invalid_unicode.json** - Invalid Unicode handling
- **Attack Vector:** Unicode parsing vulnerabilities
- **Description:** Invalid unicode sequences (unclosed surrogates, null chars)

**08_null_edge_cases.json** - Null values in data positions
- **Attack Vector:** Null pointer/type confusion
- **Description:** All null values to test null handling

**11_value_edge_cases.json** - Extreme numeric values
- **Attack Vector:** Floating point vulnerabilities
- **Description:** Extreme numbers (scientific notation, infinity, NaN)

### Semantic/Schema Cases
**06_cyclical_reference.json** - Reference loops
- **Attack Vector:** Infinite recursion via circular references
- **Description:** Schema definitions that reference each other in cycles

**07_recursive_schema.json** - Self-referencing schemas
- **Attack Vector:** Stack overflow via self-reference
- **Description:** Schema that references itself through nested property

**15_malformed_refs.json** - File traversal and remote execution
- **Attack Vector:** Path traversal, remote file access
- **Description:** Malicious $ref paths (../../../etc/passwd, file://, http://)

**19_conditional_bombs.json** - Conditional schema complexity
- **Attack Vector:** Conditional logic complexity
- **Description:** Complex if/then/else conditional validation logic

### Complexity Attacks
**09_large_payload.json** - Memory exhaustion
- **Attack Vector:** Memory consumption attack
- **Description:** Extremely long string field (10k+ characters)

**10_deep_nesting.json** - Stack overflow via deep nesting
- **Attack Vector:** Stack exhaustion
- **Description:** Objects nested 15+ levels deep

**12_exponential_expansion.json** - Reference explosion
- **Attack Vector:** Schema expansion bomb
- **Description:** Nested allOf references causing exponential expansion

**14_schema_bomb.json** - Validation complexity bomb
- **Attack Vector:** Validation performance attack
- **Description:** Nested arrays with aggressive minItems constraints

**17_regex.json** - Regular expression DoS (ReDoS)
- **Attack Vector:** Catastrophic regex backtracking
- **Description:** Catastrophic regex patterns (^(C+)+A$, ^(a*)*$)

**18_integer_overflow.json** - Integer constraint overflow
- **Attack Vector:** Integer overflow vulnerabilities
- **Description:** Extreme integer values beyond safe limits

### Injection Attacks
**05_escape_injection.json** - Escape sequences and injection
- **Attack Vector:** String escape vulnerabilities
- **Description:** Escaped quotes, newlines, and control characters

**13_injection_attack.json** - Prototype pollution
- **Attack Vector:** JavaScript prototype pollution
- **Description:** Schema with __proto__, constructor, and eval patterns

**16_mixed_attacks.json** - Multiple attack vectors combined
- **Attack Vector:** Multiple simultaneous attacks
- **Description:** Combined prototype pollution, empty keys, nulls, and deep nesting

**20_format_injection.json** - Format string attacks
- **Attack Vector:** Format string injection
- **Description:** Format specifiers (%s, %d, %f) in description field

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