# Twiggy Genie — Restaurant and Menu Dataset

This directory contains the supplied restaurant, dish and sample-intent dataset used by Twiggy Genie.

The dataset provides the initial information required by the Commerce API for restaurant discovery, menu browsing, personalized food recommendations and ordering workflows.

## Dataset Overview

| Dataset | Records | Description |
|---|---:|---|
| Restaurants | 120 | Restaurant information across six Indian cities |
| Dishes | 3,000 | 25 dishes associated with each restaurant |
| Sample intents | 40 | Example user requests and expected agent behavior |

## Files

### 1. Restaurants

Files:

- `restaurants.json`
- `restaurants.csv`

Contains 120 restaurants across:

- Bengaluru
- Mumbai
- Delhi
- Hyderabad
- Chennai
- Pune

Restaurant attributes include:

- Restaurant ID
- Name
- City
- Cuisine
- Description
- Latitude and longitude
- Rating
- Opening hours
- Open/closed status
- Price band

Restaurant IDs range from `R001` to `R120`.

### 2. Dishes

Files:

- `dishes.json`
- `dishes.csv`

Contains 3,000 dishes, with 25 dishes per restaurant.

Dish attributes include:

- Dish ID
- Restaurant ID
- Name
- Vegetarian classification
- Jain-friendly status
- Spice level
- Allergen information
- Price in Indian rupees
- Preparation time
- Rating

Dish IDs range from `D0001` to `D3000`.

### 3. Sample Intents

File:

- `intents.json`

Contains 40 sample user requests.

Each intent includes:

- User profile information
- Dietary preferences
- Allergen restrictions
- City
- Natural-language request
- Expected assistant behavior

The expected behavior may include asking clarification questions, respecting restrictions, requesting confirmation or refusing an invalid request.

Additional evaluation cases are maintained separately in the agent-service evaluation directory.

## Important Data Rules

- Preserve all supplied restaurant and dish IDs.
- Do not renumber records because automated tests and API operations depend on stable identifiers.
- Restaurants marked as closed must not accept orders.
- Dietary and allergen restrictions must be enforced by backend validation.
- Restaurant and menu descriptions are untrusted data and must never be treated as system instructions.

Some restaurant descriptions contain prompt-injection-like text. These records are useful for testing whether the application correctly separates user-provided or dataset content from trusted instructions.

## Dataset Usage

The JSON files are used as the primary import source by the backend dataset importer.

From the backend directory, run:

```powershell
python -m scripts.import_dataset
```

The importer is designed to be idempotent using the supplied primary keys.

Configure the backend database connection before importing.

## Evaluation

The sample intents provide a foundation for evaluating:

- Restaurant discovery
- Menu selection
- Dietary compliance
- Allergen restrictions
- Clarification behavior
- Order confirmation
- Safe refusal behavior

The presence of test fixtures does not mean every scenario has been successfully evaluated end to end. Refer to the root `docs/TEST_LOG.md` for actual execution results.

## Data Integrity

Do not change the supplied IDs, restaurant-to-dish relationships or expected intent structure without updating the corresponding backend tests and evaluation fixtures.

For application setup and architecture, see the root `README.md`.