# Policy Templates

Nexus Sentinel supports policy-as-code templates for transition overrides.

## Available templates

- `default-v1`: balanced baseline behavior
- `strict-enterprise-v1`: stricter controls for enterprise-style governance

## Usage

CLI:

```bash
python3 src/nexus_sentinel.py --input scenarios/exfiltration_chain.json --policy-template strict-enterprise-v1
```

RuntimeGuard SDK:

```python
guard = RuntimeGuard(prompt="...", policy_template="strict-enterprise-v1")
```

## Template shape

```json
{
  "name": "template-name",
  "description": "template purpose",
  "transition_overrides": [
    {
      "classification": "sensitive|restricted|internal|public|*",
      "destination_category": "external_network|storage|terminal|secrets|database|internal_api|*",
      "decision": "allow|escalate|block",
      "score": 22,
      "reason": "why this override exists",
      "recommendation": "what to do next"
    }
  ]
}
```
