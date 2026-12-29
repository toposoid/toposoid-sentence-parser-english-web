# toposoid-sentence-parser-english-web
This is a WEB API that works as a microservice within the Toposoid project.
Toposoid is a knowledge base construction platform.(see [Toposoid Root Project](https://github.com/toposoid/toposoid.git))
This Microservice analyzes dependency's structure of English sentences and outputs the result in JSON.

[![Test And Build](https://github.com/toposoid/toposoid-sentence-parser-english-web/actions/workflows/action-main.yml/badge.svg)](https://github.com/toposoid/toposoid-sentence-parser-english-web/actions/workflows/action-main.yml)

## Requirements
* Docker version 29.4.x, or later
* docker-compose version 5.1.x

### Memory requirements For Standalone
* Required: at least 3GB of RAM
* Required: at least 2.28GB of HDD(Docker Image Size)

## Setup For Standalone
```bssh
docker compose up -d
```
The first startup takes a long time until docker pull finishes.

## Usage
- Execute the following on the Docker host.
```bash
TOKEN=$(docker exec -i $(docker ps --format '{{.ID}}\t{{.Image}}' | awk '$2 ~ /toposoid-sentence-parser-english-web/ {print $1}') bash -c "cd /app/toposoid-sentence-parser-english-web && ./get_test_token.sh") && curl -X POST -H "Content-Type: application/json" -H 'X_TOPOSOID_TRANSVERSAL_STATE: {"userId":"ossuser", "username":"guest", "roleId":0, "csrfToken":"'$TOKEN'"}' -d '{
  "premise": [],
  "claim": [
    {
      "propositionId": "612bf3d6-bdb5-47b9-a3a6-185015c8c414",
      "sentenceId": "4a2994a1-ec7a-438b-a290-0cfb563a5170",
      "knowledge": {
        "sentence": "This is a test.",
        "lang": "en_US",
        "extentInfoJson": "{}",
        "isNegativeSentence": false,
        "knowledgeForImages": [],
        "knowledgeForTables": [],
        "knowledgeForDocument": {
          "id": "",
          "filename": "",
          "url": "",
          "titleOfTopPage": ""
        },
        "documentPageReference": {
          "pageNo": -1,
          "references": [],
          "tableOfContents": [],
          "headlines": []
        }
      }
    }
  ],
  "actionModeType": 0
}' http://localhost:9007/analyze
```
Currently, isNegativeSentence is always set to false when registering data.

## Output
```json
{
  "analyzedSentenceObjects": [
    {
      "nodeMap": {
        "4a2994a1-ec7a-438b-a290-0cfb563a5170-0": {
          "nodeId": "4a2994a1-ec7a-438b-a290-0cfb563a5170-0",
          "propositionId": "612bf3d6-bdb5-47b9-a3a6-185015c8c414",
          "sentenceId": "4a2994a1-ec7a-438b-a290-0cfb563a5170",
          "predicateArgumentStructure": {
            "currentId": 0,
            "parentId": 1,
            "isMainSection": true,
            "surface": "This",
            "normalizedName": "this",
            "dependType": "-",
            "caseType": "nsubj",
            "isDenialWord": false,
            "isConditionalConnection": false,
            "normalizedNameYomi": "",
            "surfaceYomi": "",
            "modalityType": "-",
            "parallelType": "-",
            "nodeType": 1,
            "morphemes": [
              "PRON"
            ],
            "caseGroupType": 0,
            "casePhraseId": "",
            "casePhrase": ""
          },
          "localContext": {
            "lang": "en_US",
            "namedEntities": {},
            "rangeExpressions": {
              "": {}
            },
            "categories": {},
            "domains": {},
            "knowledgeFeatureReferences": [],
            "properNouns": {}
          }
        },
        "4a2994a1-ec7a-438b-a290-0cfb563a5170-1": {
          "nodeId": "4a2994a1-ec7a-438b-a290-0cfb563a5170-1",
          "propositionId": "612bf3d6-bdb5-47b9-a3a6-185015c8c414",
          "sentenceId": "4a2994a1-ec7a-438b-a290-0cfb563a5170",
          "predicateArgumentStructure": {
            "currentId": 1,
            "parentId": 1,
            "isMainSection": true,
            "surface": "is",
            "normalizedName": "be",
            "dependType": "-",
            "caseType": "ROOT",
            "isDenialWord": false,
            "isConditionalConnection": false,
            "normalizedNameYomi": "",
            "surfaceYomi": "",
            "modalityType": "-",
            "parallelType": "-",
            "nodeType": 1,
            "morphemes": [
              "AUX"
            ],
            "caseGroupType": 0,
            "casePhraseId": "",
            "casePhrase": ""
          },
          "localContext": {
            "lang": "en_US",
            "namedEntities": {},
            "rangeExpressions": {
              "": {}
            },
            "categories": {},
            "domains": {},
            "knowledgeFeatureReferences": [],
            "properNouns": {}
          }
        },
        "4a2994a1-ec7a-438b-a290-0cfb563a5170-2": {
          "nodeId": "4a2994a1-ec7a-438b-a290-0cfb563a5170-2",
          "propositionId": "612bf3d6-bdb5-47b9-a3a6-185015c8c414",
          "sentenceId": "4a2994a1-ec7a-438b-a290-0cfb563a5170",
          "predicateArgumentStructure": {
            "currentId": 2,
            "parentId": 3,
            "isMainSection": true,
            "surface": "a",
            "normalizedName": "a",
            "dependType": "-",
            "caseType": "det",
            "isDenialWord": false,
            "isConditionalConnection": false,
            "normalizedNameYomi": "",
            "surfaceYomi": "",
            "modalityType": "-",
            "parallelType": "-",
            "nodeType": 1,
            "morphemes": [
              "DET"
            ],
            "caseGroupType": 0,
            "casePhraseId": "",
            "casePhrase": ""
          },
          "localContext": {
            "lang": "en_US",
            "namedEntities": {},
            "rangeExpressions": {
              "": {}
            },
            "categories": {},
            "domains": {},
            "knowledgeFeatureReferences": [],
            "properNouns": {}
          }
        },
        "4a2994a1-ec7a-438b-a290-0cfb563a5170-3": {
          "nodeId": "4a2994a1-ec7a-438b-a290-0cfb563a5170-3",
          "propositionId": "612bf3d6-bdb5-47b9-a3a6-185015c8c414",
          "sentenceId": "4a2994a1-ec7a-438b-a290-0cfb563a5170",
          "predicateArgumentStructure": {
            "currentId": 3,
            "parentId": 1,
            "isMainSection": true,
            "surface": "test",
            "normalizedName": "test",
            "dependType": "-",
            "caseType": "attr",
            "isDenialWord": false,
            "isConditionalConnection": false,
            "normalizedNameYomi": "",
            "surfaceYomi": "",
            "modalityType": "-",
            "parallelType": "-",
            "nodeType": 1,
            "morphemes": [
              "NOUN"
            ],
            "caseGroupType": 0,
            "casePhraseId": "",
            "casePhrase": ""
          },
          "localContext": {
            "lang": "en_US",
            "namedEntities": {},
            "rangeExpressions": {
              "": {}
            },
            "categories": {},
            "domains": {},
            "knowledgeFeatureReferences": [],
            "properNouns": {}
          }
        },
        "4a2994a1-ec7a-438b-a290-0cfb563a5170-4": {
          "nodeId": "4a2994a1-ec7a-438b-a290-0cfb563a5170-4",
          "propositionId": "612bf3d6-bdb5-47b9-a3a6-185015c8c414",
          "sentenceId": "4a2994a1-ec7a-438b-a290-0cfb563a5170",
          "predicateArgumentStructure": {
            "currentId": 4,
            "parentId": 1,
            "isMainSection": true,
            "surface": ".",
            "normalizedName": ".",
            "dependType": "-",
            "caseType": "punct",
            "isDenialWord": false,
            "isConditionalConnection": false,
            "normalizedNameYomi": "",
            "surfaceYomi": "",
            "modalityType": "-",
            "parallelType": "-",
            "nodeType": 1,
            "morphemes": [
              "PUNCT"
            ],
            "caseGroupType": 0,
            "casePhraseId": "",
            "casePhrase": ""
          },
          "localContext": {
            "lang": "en_US",
            "namedEntities": {},
            "rangeExpressions": {
              "": {}
            },
            "categories": {},
            "domains": {},
            "knowledgeFeatureReferences": [],
            "properNouns": {}
          }
        }
      },
      "edgeList": [
        {
          "sourceId": "4a2994a1-ec7a-438b-a290-0cfb563a5170-0",
          "destinationId": "4a2994a1-ec7a-438b-a290-0cfb563a5170-1",
          "caseStr": "nsubj",
          "dependType": "-",
          "parallelType": "-",
          "hasInclusion": false,
          "logicType": "-"
        },
        {
          "sourceId": "4a2994a1-ec7a-438b-a290-0cfb563a5170-2",
          "destinationId": "4a2994a1-ec7a-438b-a290-0cfb563a5170-3",
          "caseStr": "det",
          "dependType": "-",
          "parallelType": "-",
          "hasInclusion": false,
          "logicType": "-"
        },
        {
          "sourceId": "4a2994a1-ec7a-438b-a290-0cfb563a5170-3",
          "destinationId": "4a2994a1-ec7a-438b-a290-0cfb563a5170-1",
          "caseStr": "attr",
          "dependType": "-",
          "parallelType": "-",
          "hasInclusion": false,
          "logicType": "-"
        },
        {
          "sourceId": "4a2994a1-ec7a-438b-a290-0cfb563a5170-4",
          "destinationId": "4a2994a1-ec7a-438b-a290-0cfb563a5170-1",
          "caseStr": "punct",
          "dependType": "-",
          "parallelType": "-",
          "hasInclusion": false,
          "logicType": "-"
        }
      ],
      "knowledgeBaseSemiGlobalNode": {
        "sentenceId": "4a2994a1-ec7a-438b-a290-0cfb563a5170",
        "propositionId": "612bf3d6-bdb5-47b9-a3a6-185015c8c414",
        "documentId": "",
        "sentence": "This is a test.",
        "sentenceType": 1,
        "localContextForFeature": {
          "lang": "en_US",
          "knowledgeFeatureReferences": []
        }
      },
      "deductionResult": {
        "authenticityType": 0,
        "coveredPropositionEdges": [],
        "evidenceKnowledgeList": [],
        "deductionPhaseType": 1
      }
    }
  ],
  "deductionConfiguration": {
    "actionModeType": 0,
    "llmModel": "",
    "llmModelHyperParameters": {},
    "maxTargetKnowledgeCount": 10
  }
}
```

## Note
* This microservice uses 9007 as the default port.
* The meaning of premise is a premise as a proposition, and it corresponds to A of A → B in a logical formula. Therefore, it is set when there is a condition for the claim. Unless there are special conditions, it is not necessary to set the premise.

## License
This program is offered under a commercial and under the AGPL license.
For commercial licensing, contact us at https://toposoid.com/contact.  For AGPL licensing, see below.

AGPL licensing:
This program is free software: you can redistribute it and/or modify
it under the terms of the GNU Affero General Public License as published by
the Free Software Foundation, either version 3 of the License, or
(at your option) any later version.

This program is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
GNU Affero General Public License for more details.

You should have received a copy of the GNU Affero General Public License
along with this program.  If not, see <https://www.gnu.org/licenses/>.

## Author
* Makoto Kubodera([Linked Ideal LLC.](https://linked-ideal.com/))

Thank you!
