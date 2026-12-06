'''
  Copyright (C) 2025  Linked Ideal LLC.[https://linked-ideal.com/]
 
  This program is free software: you can redistribute it and/or modify
  it under the terms of the GNU Affero General Public License as
  published by the Free Software Foundation, version 3.
 
  This program is distributed in the hope that it will be useful,
  but WITHOUT ANY WARRANTY; without even the implied warranty of
  MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
  GNU Affero General Public License for more details.
 
  You should have received a copy of the GNU Affero General Public License
  along with this program.  If not, see <http://www.gnu.org/licenses/>.
'''

from fastapi.testclient import TestClient
from api import app
from ToposoidCommon.model import AnalyzedSentenceObjects, TransversalState, InputSentenceForParser, KnowledgeForParser, Knowledge, KeyValueStoreInfo
import pytest
from functools import reduce
from fastapi.encoders import jsonable_encoder
import uuid
from ToposoidCommon import SentenceType, ActionModeType
import ToposoidCommon as tc
#This is a unit test module
#client = TestClient(app)
IN_MEMORY_DB_UTILS =  tc.InMemoryDbUtils()
RSA_UTILS = tc.RsaUtils()


class TestToposoidContentsAdminWeb(object):

    client = TestClient(app)
    apiToken = "hauApeYNdWgUg4Td0mT38d/TKx1hWX2QdbRc2kXPRi7iYIW9X+SmhnmivFuiPsLNOzaeIDPCpopZaMQE8JCkAA=="
    transversalStateOnInitialState = TransversalState(userId="ossuser", username="guest", roleId=0, csrfToken = RSA_UTILS.encrypt("ossuser"+apiToken))
    transversalState = TransversalState(userId="test-user", username="guest", roleId=0, csrfToken = apiToken)
    transversalStateStr = str(jsonable_encoder(transversalState))

    @classmethod
    def setup_class(cls):    
        IN_MEMORY_DB_UTILS.setData(KeyValueStoreInfo(identifier=cls.transversalState.userId, key="TOPOSOID_API_TOKEN", value=cls.apiToken), cls.transversalStateOnInitialState)

    @classmethod
    def teardown_class(cls):    
        IN_MEMORY_DB_UTILS.removeData(KeyValueStoreInfo(identifier=cls.transversalState.userId, key="TOPOSOID_API_TOKEN", value=""), cls.transversalState)


    def test_PremiseAndClaimEmpty(self):
        try:
            input = InputSentenceForParser(premise=[], claim=[], actionModeType=ActionModeType.UNSPECIFIED.value)
            response = self.client.post("/analyze",
                                headers={"Content-Type": "application/json", "X_TOPOSOID_TRANSVERSAL_STATE": self.transversalStateStr},
                                json=jsonable_encoder(input))    
            assert response.status_code == 200
            asos = AnalyzedSentenceObjects.parse_obj(response.json())        
            assert len(asos.analyzedSentenceObjects) == 0
        except Exception:
            pytest.fail("Unexpected Error ..")


    def test_PremiseOneSentenceAndClaimEmpty(self):
        knowledge1 = Knowledge(sentence = "The answer is blown'in the wind.", lang = "en_US", extentInfoJson = "{}")
        premise = KnowledgeForParser(propositionId=str(uuid.uuid1()), sentenceId=str(uuid.uuid1()), knowledge = knowledge1)
        input = InputSentenceForParser(premise=[premise], claim=[], actionModeType=ActionModeType.UNSPECIFIED.value)
        response = self.client.post("/analyze",
                            headers={"Content-Type": "application/json", "X_TOPOSOID_TRANSVERSAL_STATE": self.transversalStateStr},
                            json=jsonable_encoder(input))
        assert response.status_code == 400        


    def test_PremiseEnmptyAndClaimOneSentence(self):
        knowledge1 = Knowledge(sentence = "The answer is blown'in the wind.", lang = "en_US", extentInfoJson = "{}")
        claim = KnowledgeForParser(propositionId=str(uuid.uuid1()), sentenceId=str(uuid.uuid1()), knowledge = knowledge1)
        input = InputSentenceForParser(premise=[], claim=[claim], actionModeType=ActionModeType.UNSPECIFIED.value)
        response = self.client.post("/analyze",
                            headers={"Content-Type": "application/json", "X_TOPOSOID_TRANSVERSAL_STATE": self.transversalStateStr},
                            json=jsonable_encoder(input))    
        assert response.status_code == 200
        asos = AnalyzedSentenceObjects.parse_obj(response.json())
        assert len(asos.analyzedSentenceObjects) == 1
        aso = asos.analyzedSentenceObjects[0]
        assert aso.knowledgeBaseSemiGlobalNode.sentenceType == SentenceType.CLAIM.value
        scoresSorted = sorted(aso.nodeMap.values(), key=lambda x:x.predicateArgumentStructure.currentId) 
        sentence =  reduce(lambda a, b: a + " " + b.predicateArgumentStructure.surface, scoresSorted, "")
        assert sentence.replace(" .", ".").strip() == "The answer is blown'in the wind."


    def test_NegativeSimpleSentence(self):

        knowledge1 = Knowledge(sentence = "The problem does not seem soluble.", lang = "en_US", extentInfoJson = "{}")
        claim = KnowledgeForParser(propositionId=str(uuid.uuid1()), sentenceId=str(uuid.uuid1()), knowledge = knowledge1)
        input = InputSentenceForParser(premise=[], claim=[claim], actionModeType=ActionModeType.UNSPECIFIED.value)
    
        response = self.client.post("/analyze",
                                headers={"Content-Type": "application/json", "X_TOPOSOID_TRANSVERSAL_STATE": self.transversalStateStr},
                                json=jsonable_encoder(input))    
        assert response.status_code == 200
        asos = AnalyzedSentenceObjects.parse_obj(response.json())
        for aso in asos.analyzedSentenceObjects:
            scoresSorted = sorted(aso.nodeMap.values(), key=lambda x:x.predicateArgumentStructure.currentId)
            surfaces = []
            caseTypes = []
            denialIndex = -1
            for i, x in enumerate(scoresSorted):
                surfaces.append(x.predicateArgumentStructure.surface)
                caseTypes.append(x.predicateArgumentStructure.caseType)
                if x.predicateArgumentStructure.isDenialWord: denialIndex  = i
            sentence = " ".join(surfaces).replace(" .", ".")
            assert sentence == "The problem does not seem soluble."
            assert caseTypes == ['det', 'nsubj', 'aux', 'neg', 'ROOT', 'oprd', 'punct']
            assert denialIndex == 4 


    def test_PremiseOneSentencetyAndClaimOneSentence(self):
        knowledge1 = Knowledge(sentence = "You may say I'm a dreamer, But I'm not the only one.", lang = "en_US", extentInfoJson = "{}")
        knowledge2 = Knowledge(sentence = "I hope someday you'll join us And the world will live as one.", lang = "en_US", extentInfoJson = "{}")
        premise = KnowledgeForParser(propositionId=str(uuid.uuid1()), sentenceId=str(uuid.uuid1()), knowledge = knowledge1)
        claim = KnowledgeForParser(propositionId=str(uuid.uuid1()), sentenceId=str(uuid.uuid1()), knowledge = knowledge2)
        input = InputSentenceForParser(premise=[premise], claim=[claim], actionModeType=ActionModeType.UNSPECIFIED.value)

        response = self.client.post("/analyze",
                            headers={"Content-Type": "application/json", "X_TOPOSOID_TRANSVERSAL_STATE": self.transversalStateStr},
                            json=jsonable_encoder(input))    
        assert response.status_code == 200
        asos = AnalyzedSentenceObjects.parse_obj(response.json())
        assert len(asos.analyzedSentenceObjects) == 2
        for aso in asos.analyzedSentenceObjects:
            scoresSorted = sorted(aso.nodeMap.values(), key=lambda x:x.predicateArgumentStructure.currentId) 
            sentence =  reduce(lambda a, b: a + " " + b.predicateArgumentStructure.surface, scoresSorted, "").replace(" .", ".").replace(" ,", ",").replace(" '", "'").strip()
            if aso.knowledgeBaseSemiGlobalNode.sentenceType == SentenceType.PREMISE.value:
                assert sentence == "You may say I'm a dreamer, But I'm not the only one."
            elif aso.knowledgeBaseSemiGlobalNode.sentenceType == SentenceType.CLAIM.value:
                assert sentence == "I hope someday you'll join us And the world will live as one."
            else:
                pytest.fail("Unexpected Error ..")

    def test_PremiseMultipleSentencetyAndClaimMultipleSentence(self):

        knowledge1 = Knowledge(sentence = "Just The Way You Are!", lang = "en_US", extentInfoJson = "{}")
        knowledge2 = Knowledge(sentence = "The answer is blown'in the wind.", lang = "en_US", extentInfoJson = "{}")
        knowledge3 = Knowledge(sentence = "You may say I'm a dreamer, But I'm not the only one.", lang = "en_US", extentInfoJson = "{}")
        knowledge4 = Knowledge(sentence = "I hope someday you'll join us And the world will live as one.", lang = "en_US", extentInfoJson = "{}")
        premise1 = KnowledgeForParser(propositionId=str(uuid.uuid1()), sentenceId=str(uuid.uuid1()), knowledge = knowledge1)
        premise2 = KnowledgeForParser(propositionId=str(uuid.uuid1()), sentenceId=str(uuid.uuid1()), knowledge = knowledge2)
        claim1 = KnowledgeForParser(propositionId=str(uuid.uuid1()), sentenceId=str(uuid.uuid1()), knowledge = knowledge3)
        claim2 = KnowledgeForParser(propositionId=str(uuid.uuid1()), sentenceId=str(uuid.uuid1()), knowledge = knowledge4)
        input = InputSentenceForParser(premise=[premise1, premise2], claim=[claim1, claim2], actionModeType=ActionModeType.UNSPECIFIED.value)

        response = self.client.post("/analyze",
                            headers={"Content-Type": "application/json", "X_TOPOSOID_TRANSVERSAL_STATE": self.transversalStateStr},
                            json=jsonable_encoder(input))    
        assert response.status_code == 200
        asos = AnalyzedSentenceObjects.parse_obj(response.json())
        assert len(asos.analyzedSentenceObjects) == 4
        for aso in asos.analyzedSentenceObjects:
            scoresSorted = sorted(aso.nodeMap.values(), key=lambda x:x.predicateArgumentStructure.currentId) 
            sentence =  reduce(lambda a, b: a + " " + b.predicateArgumentStructure.surface, scoresSorted, "").replace(" .", ".").replace(" ,", ",").replace(" '", "'").strip()
            if aso.knowledgeBaseSemiGlobalNode.sentenceType == SentenceType.PREMISE.value:
                assert sentence == "Just The Way You Are !" or sentence == "The answer is blown'in the wind."
            elif aso.knowledgeBaseSemiGlobalNode.sentenceType == SentenceType.CLAIM.value:
                assert sentence == "You may say I'm a dreamer, But I'm not the only one." or sentence == "I hope someday you'll join us And the world will live as one."
            else:
                pytest.fail("Unexpected Error ..")


    def test_SimpleSentenceWithQuantitativeExpressions0(self):

        knowledge1 = Knowledge(sentence = "His weight is 70kg.", lang = "en_US", extentInfoJson = "{}")
        claim = KnowledgeForParser(propositionId=str(uuid.uuid1()), sentenceId=str(uuid.uuid1()), knowledge = knowledge1)
        input = InputSentenceForParser(premise=[], claim=[claim], actionModeType=ActionModeType.UNSPECIFIED.value)

        response = self.client.post("/analyze",
                            headers={"Content-Type": "application/json", "X_TOPOSOID_TRANSVERSAL_STATE": self.transversalStateStr},
                            json=jsonable_encoder(input))    
        assert response.status_code == 200
        asos = AnalyzedSentenceObjects.parse_obj(response.json())
        for aso in asos.analyzedSentenceObjects:
            scoresSorted = sorted(aso.nodeMap.values(), key=lambda x:x.predicateArgumentStructure.currentId)
            surfaces = []
            caseTypes = []
            quantity = ""
            unit = ""
            range  = ""  
            prefix = ""  
            for x in scoresSorted:
                surfaces.append(x.predicateArgumentStructure.surface)
                caseTypes.append(x.predicateArgumentStructure.caseType)
                if "70" in x.localContext.rangeExpressions:
                    quantity = x.localContext.rangeExpressions["70"]["quantity"]
                    unit = x.localContext.rangeExpressions["70"]["unit"]
                    range = x.localContext.rangeExpressions["70"]["range"]
                    prefix = x.localContext.rangeExpressions["70"]["prefix"]
            sentence = " ".join(surfaces).replace(" .", ".")
            assert sentence == "His weight is 70 kg."
            assert quantity == "70.0"
            assert unit == "GRAM"
            assert range == "70.0"
            assert prefix == "KILO"

    def test_SimpleSentenceWithQuantitativeExpressions1(self):
        knowledge1 = Knowledge(sentence = "His weight is over 70kg.", lang = "en_US", extentInfoJson = "{}")
        claim = KnowledgeForParser(propositionId=str(uuid.uuid1()), sentenceId=str(uuid.uuid1()), knowledge = knowledge1)
        input = InputSentenceForParser(premise=[], claim=[claim], actionModeType=ActionModeType.UNSPECIFIED.value)

        response = self.client.post("/analyze",
                            headers={"Content-Type": "application/json", "X_TOPOSOID_TRANSVERSAL_STATE": self.transversalStateStr},
                            json=jsonable_encoder(input))                           
        assert response.status_code == 200
        asos = AnalyzedSentenceObjects.parse_obj(response.json())
        for aso in asos.analyzedSentenceObjects:
            scoresSorted = sorted(aso.nodeMap.values(), key=lambda x:x.predicateArgumentStructure.currentId)
            surfaces = []
            caseTypes = []
            quantity = ""
            unit = ""
            range  = ""    
            prefix = ""
            for x in scoresSorted:
                surfaces.append(x.predicateArgumentStructure.surface)
                caseTypes.append(x.predicateArgumentStructure.caseType)
                if "70" in x.localContext.rangeExpressions:
                    quantity = x.localContext.rangeExpressions["70"]["quantity"]
                    unit = x.localContext.rangeExpressions["70"]["unit"]
                    range = x.localContext.rangeExpressions["70"]["range"]
                    prefix = x.localContext.rangeExpressions["70"]["prefix"]
                    
            sentence = " ".join(surfaces).replace(" .", ".")
            assert sentence == "His weight is over 70 kg."
            assert quantity == "70.0"
            assert unit == "GRAM"
            assert range == ">70.0"
            assert prefix == "KILO"

    def test_SimpleSentenceWithQuantitativeExpressions2(self):
        knowledge1 = Knowledge(sentence = "Its stock price has risen by more than $ 10.", lang = "en_US", extentInfoJson = "{}")
        claim = KnowledgeForParser(propositionId=str(uuid.uuid1()), sentenceId=str(uuid.uuid1()), knowledge = knowledge1)
        input = InputSentenceForParser(premise=[], claim=[claim], actionModeType=ActionModeType.UNSPECIFIED.value)

        response = self.client.post("/analyze",
                            headers={"Content-Type": "application/json", "X_TOPOSOID_TRANSVERSAL_STATE": self.transversalStateStr},
                            json=jsonable_encoder(input))    
        assert response.status_code == 200
        asos = AnalyzedSentenceObjects.parse_obj(response.json())
        for aso in asos.analyzedSentenceObjects:
            scoresSorted = sorted(aso.nodeMap.values(), key=lambda x:x.predicateArgumentStructure.currentId)
            surfaces = []
            caseTypes = []
            quantity = ""
            unit = ""
            range  = ""    
            prefix = ""
            for x in scoresSorted:
                surfaces.append(x.predicateArgumentStructure.surface)
                caseTypes.append(x.predicateArgumentStructure.caseType)
                if "$ 10" in x.localContext.rangeExpressions:
                    quantity = x.localContext.rangeExpressions["$ 10"]["quantity"]
                    unit = x.localContext.rangeExpressions["$ 10"]["unit"]
                    range = x.localContext.rangeExpressions["$ 10"]["range"]
                    prefix = x.localContext.rangeExpressions["$ 10"]["prefix"]
                    
            sentence = " ".join(surfaces).replace(" .", ".")
            assert sentence == "Its stock price has risen by more than $ 10."
            assert quantity == "10.0"
            assert unit == "DOLLER"
            assert range == ">$10.0"
            assert prefix == ""

    def test_SimpleSentenceWithQuantitativeExpressions3(self):

        knowledge1 = Knowledge(sentence = "The height limit is 170cm.", lang = "en_US", extentInfoJson = "{}")
        claim = KnowledgeForParser(propositionId=str(uuid.uuid1()), sentenceId=str(uuid.uuid1()), knowledge = knowledge1)
        input = InputSentenceForParser(premise=[], claim=[claim], actionModeType=ActionModeType.UNSPECIFIED.value)

        response = self.client.post("/analyze",
                            headers={"Content-Type": "application/json", "X_TOPOSOID_TRANSVERSAL_STATE": self.transversalStateStr},
                            json=jsonable_encoder(input))    
        assert response.status_code == 200
        asos = AnalyzedSentenceObjects.parse_obj(response.json())
        for aso in asos.analyzedSentenceObjects:
            scoresSorted = sorted(aso.nodeMap.values(), key=lambda x:x.predicateArgumentStructure.currentId)
            surfaces = []
            caseTypes = []
            quantity = ""
            unit = ""
            range  = ""    
            prefix = ""
            for x in scoresSorted:
                surfaces.append(x.predicateArgumentStructure.surface)
                caseTypes.append(x.predicateArgumentStructure.caseType)
                if "170" in x.localContext.rangeExpressions:
                    quantity = x.localContext.rangeExpressions["170"]["quantity"]
                    unit = x.localContext.rangeExpressions["170"]["unit"]
                    range = x.localContext.rangeExpressions["170"]["range"]
                    prefix = x.localContext.rangeExpressions["170"]["prefix"]
                    
            sentence = " ".join(surfaces).replace(" .", ".")
            assert sentence == "The height limit is 170 cm."
            assert quantity == "170.0"
            assert unit == "Metre"
            assert range == "170.0"
            assert prefix == "CENTI"
        
    def test_SimpleSentenceWithQuantitativeExpressions4(self):

        knowledge1 = Knowledge(sentence = "The deadline was April 1, 2022.", lang = "en_US", extentInfoJson = "{}")
        claim = KnowledgeForParser(propositionId=str(uuid.uuid1()), sentenceId=str(uuid.uuid1()), knowledge = knowledge1)
        input = InputSentenceForParser(premise=[], claim=[claim], actionModeType=ActionModeType.UNSPECIFIED.value)

        response = self.client.post("/analyze",
                            headers={"Content-Type": "application/json", "X_TOPOSOID_TRANSVERSAL_STATE": self.transversalStateStr},
                            json=jsonable_encoder(input))    
        #The deadline was April 1, 2022.
        #The deadline is from April 2022 to April 2023.
        assert response.status_code == 200
        asos = AnalyzedSentenceObjects.parse_obj(response.json())
        for aso in asos.analyzedSentenceObjects:
            scoresSorted = sorted(aso.nodeMap.values(), key=lambda x:x.predicateArgumentStructure.currentId)
            surfaces = []
            caseTypes = []
            quantity = ""
            unit = ""
            range  = ""        
            for x in scoresSorted:
                surfaces.append(x.predicateArgumentStructure.surface)
                caseTypes.append(x.predicateArgumentStructure.caseType)
                if "April 1, 2022" in x.localContext.rangeExpressions:
                    quantity = x.localContext.rangeExpressions["April 1, 2022"]["quantity"]
                    unit = x.localContext.rangeExpressions["April 1, 2022"]["unit"]
                    range = x.localContext.rangeExpressions["April 1, 2022"]["range"]
                    
            sentence = " ".join(surfaces).replace(" .", ".")
            assert sentence == "The deadline was April 1 , 2022."
            assert quantity == "2022-04-01"
            assert unit == ""
            assert range == "2022-04-01"
        

    def test_SimpleSentenceWithQuantitativeExpressions5(self):
        knowledge1 = Knowledge(sentence = "The deadline was 23:59:59.", lang = "en_US", extentInfoJson = "{}")
        claim = KnowledgeForParser(propositionId=str(uuid.uuid1()), sentenceId=str(uuid.uuid1()), knowledge = knowledge1)
        input = InputSentenceForParser(premise=[], claim=[claim], actionModeType=ActionModeType.UNSPECIFIED.value)

        response = self.client.post("/analyze",
                            headers={"Content-Type": "application/json", "X_TOPOSOID_TRANSVERSAL_STATE": self.transversalStateStr},
                            json=jsonable_encoder(input))    
        assert response.status_code == 200
        asos = AnalyzedSentenceObjects.parse_obj(response.json())
        for aso in asos.analyzedSentenceObjects:
            scoresSorted = sorted(aso.nodeMap.values(), key=lambda x:x.predicateArgumentStructure.currentId)
            surfaces = []
            caseTypes = []
            quantity = ""
            unit = ""
            range  = ""    
            
            for x in scoresSorted:
                surfaces.append(x.predicateArgumentStructure.surface)
                caseTypes.append(x.predicateArgumentStructure.caseType)
                if "23:59:59" in x.localContext.rangeExpressions:
                    quantity = x.localContext.rangeExpressions["23:59:59"]["quantity"]
                    unit = x.localContext.rangeExpressions["23:59:59"]["unit"]
                    range = x.localContext.rangeExpressions["23:59:59"]["range"]
                    
            sentence = " ".join(surfaces).replace(" .", ".")
            assert sentence == "The deadline was 23:59:59."
            assert quantity == "23:59:59"
            assert unit == ""
            assert range == "23:59:59"
            


    def test_IrregularSimpleSentence(self):
        try:
            knowledge1 = Knowledge(sentence = "!#$%&Y'\"UIO\n strange =*+<H`OJWKFHgb", lang = "en_US", extentInfoJson = "{}")
            claim = KnowledgeForParser(propositionId=str(uuid.uuid1()), sentenceId=str(uuid.uuid1()), knowledge = knowledge1)
            input = InputSentenceForParser(premise=[], claim=[claim], actionModeType=ActionModeType.UNSPECIFIED.value)

            response = self.client.post("/analyze",
                                headers={"Content-Type": "application/json", "X_TOPOSOID_TRANSVERSAL_STATE": self.transversalStateStr},
                                json=jsonable_encoder(input))    
            assert response.status_code == 200
            asos = AnalyzedSentenceObjects.parse_obj(response.json())
        
        except Exception:
            pytest.fail("Unexpected Error ..")

    def test_IrregularLongSentence(self):
        try:
            #knowledge1 = Knowledge(sentence = "----------------------------・・・・・・・・・・・・・・・・・・・!#$%&Y'\"UIO\n strange =NO_REFERENCE_5d9afee2-4c10-11f0-9f26-acde48001122_10*+<H`OJWKFHgb", lang = "en_US", extentInfoJson = "{}")
            knowledge1 = Knowledge(sentence = "NO_REFERENCE_5d9afee2-4c10-11f0-9f26-acde48001122_10_NO_REFERENCE_5d9afee2-4c10-11f0-9f26-acde48001122_10", lang = "en_US", extentInfoJson = "{}")
            claim = KnowledgeForParser(propositionId=str(uuid.uuid1()), sentenceId=str(uuid.uuid1()), knowledge = knowledge1)
            input = InputSentenceForParser(premise=[], claim=[claim], actionModeType=ActionModeType.UNSPECIFIED.value)

            response = self.client.post("/analyze",
                                headers={"Content-Type": "application/json", "X_TOPOSOID_TRANSVERSAL_STATE": self.transversalStateStr},
                                json=jsonable_encoder(input))    
            assert response.status_code == 200
            asos = AnalyzedSentenceObjects.parse_obj(response.json())
        
        except Exception:
            pytest.fail("Unexpected Error ..")

    def test_IrregularLongSentence2(self):
        try:
            knowledge1 = Knowledge(sentence = "All notices hereunder and communications regarding interpretation of the terms of this Agreement and changes thereto, shall be effected by the mailing thereof by registered or certified mail, return receipt requested, postage prepaid, and addressed as follows: CONSULTANT: __________(CONSULTANT)_______________ __________(NAME)________, Project Manager  __________(ADDRESS)____________________ COMMISSION: Santa Cruz County Regional Transportation Commission (SCCRTC)  Luis Mendez, Contract Manager 1523 Pacific Ave, Santa Cruz, CA 95060", lang = "en_US", extentInfoJson = "{}")
            claim = KnowledgeForParser(propositionId=str(uuid.uuid1()), sentenceId=str(uuid.uuid1()), knowledge = knowledge1)
            input = InputSentenceForParser(premise=[], claim=[claim], actionModeType=ActionModeType.UNSPECIFIED.value)

            response = self.client.post("/analyze",
                                headers={"Content-Type": "application/json", "X_TOPOSOID_TRANSVERSAL_STATE": self.transversalStateStr},
                                json=jsonable_encoder(input))    
            assert response.status_code == 200
            asos = AnalyzedSentenceObjects.parse_obj(response.json())
        
        except Exception:
            pytest.fail("Unexpected Error ..")

    def test_IrregularLongSentence3(self):
        try:
            knowledge1 = Knowledge(sentence = "G.CONSULTANT shall not exceed milestone cost estimates as shown in Exhibit B, except with the prior written approval of the Contract Manager.", lang = "en_US", extentInfoJson = "{}")
            claim = KnowledgeForParser(propositionId=str(uuid.uuid1()), sentenceId=str(uuid.uuid1()), knowledge = knowledge1)
            input = InputSentenceForParser(premise=[], claim=[claim], actionModeType=ActionModeType.UNSPECIFIED.value)

            response = self.client.post("/analyze",
                                headers={"Content-Type": "application/json", "X_TOPOSOID_TRANSVERSAL_STATE": self.transversalStateStr},
                                json=jsonable_encoder(input))    
            assert response.status_code == 200
            asos = AnalyzedSentenceObjects.parse_obj(response.json())
        
        except Exception:
            pytest.fail("Unexpected Error ..")





    def test_Sprit(self):
        try:
            response = self.client.post("/split",
                                headers={"Content-Type": "application/json", "X_TOPOSOID_TRANSVERSAL_STATE": self.transversalStateStr},
                                json={"sentence": "The GrandCanyon was registered as a national park in 1919."})
            assert response.status_code == 200
            print(response.json())
            correctJson = [{'surface': 'GrandCanyon', 'index': 1}, {'surface': 'park', 'index': 7}]        
            assert(response.json()==correctJson)
        except Exception:
            pytest.fail("Unexpected Error ..")


    '''
    def test_SimpleSentenceWithConditionalClauses():
        response = self.client.post("/analyzeOneSentence",
                            headers={"Content-Type": "application/json"},
                            json={"propositionId": "612bf3d6-bdb5-47b9-a3a6-185015c8c414", "sentenceId": "4a2994a1-ec7a-438b-a290-0cfb563a5170", "knowledge": {"sentence": "If you heat ice, it melts.", "lang":"en_US", "extentInfoJson": "{}", "isNegativeSentence":False}})    
        assert response.status_code == 200
        aso = AnalyzedSentenceObject.parse_obj(response.json())
        scoresSorted = sorted(aso.nodeMap.values(), key=lambda x:x.currentId)
        surfaces = []
        caseTypes = []
        nodeTypes = []
        for x in scoresSorted:
            surfaces.append(x.surface)
            caseTypes.append(x.caseType)
            nodeTypes.append(x.nodeType)
        sentence = " ".join(surfaces).replace(" .", ".").replace(" ,", ",")
        assert sentence == "If you heat ice, it melts."
        assert caseTypes == ['mark', 'nsubj', 'advcl', 'dobj', 'punct', 'nsubj', 'ROOT', 'punct']
        assert nodeTypes ==  [0, 0, 0, 0, 1, 1, 1, 1]
        
    def test_SimpleSentenceWithConditionalClauses2():
        response = self.client.post("/analyzeOneSentence",
                            headers={"Content-Type": "application/json"},
                            json={"propositionId": "612bf3d6-bdb5-47b9-a3a6-185015c8c414", "sentenceId": "4a2994a1-ec7a-438b-a290-0cfb563a5170", "knowledge": {"sentence": "If you heat ice it melts.", "lang":"en_US", "extentInfoJson": "{}", "isNegativeSentence":False}})    
        assert response.status_code == 200
        aso = AnalyzedSentenceObject.parse_obj(response.json())
        scoresSorted = sorted(aso.nodeMap.values(), key=lambda x:x.currentId)
        surfaces = []
        caseTypes = []
        nodeTypes = []
        for x in scoresSorted:
            surfaces.append(x.surface)
            caseTypes.append(x.caseType)
            nodeTypes.append(x.nodeType)
        sentence = " ".join(surfaces).replace(" .", ".").replace(" ,", ",")
        assert sentence == "If you heat ice it melts."
        assert caseTypes == ['mark', 'nsubj', 'ROOT', 'dobj', 'nsubj', 'relcl', 'punct']
        assert nodeTypes ==  [0, 0, 0, 0, 1, 1, 0]

    def test_SimpleSentenceWithConditionalClauses3():
        response = self.client.post("/analyzeOneSentence",
                            headers={"Content-Type": "application/json"},
                            json={"propositionId": "612bf3d6-bdb5-47b9-a3a6-185015c8c414", "sentenceId": "4a2994a1-ec7a-438b-a290-0cfb563a5170", "knowledge": {"sentence": "I didn't bring an umbrella, as the wind is so strong today.", "lang":"en_US", "extentInfoJson": "{}", "isNegativeSentence":False}})    
        assert response.status_code == 200
        aso = AnalyzedSentenceObject.parse_obj(response.json())
        scoresSorted = sorted(aso.nodeMap.values(), key=lambda x:x.currentId)
        surfaces = []
        caseTypes = []
        nodeTypes = []
        for x in scoresSorted:
            surfaces.append(x.surface)
            caseTypes.append(x.caseType)
            nodeTypes.append(x.nodeType)
        sentence = " ".join(surfaces).replace(" .", ".").replace(" ,", ",")
        assert sentence == "I did n't bring an umbrella, as the wind is so strong today."
        assert caseTypes == ['nsubj', 'aux', 'neg', 'ROOT', 'det', 'dobj', 'punct', 'mark', 'det', 'nsubj', 'advcl', 'advmod', 'acomp', 'npadvmod', 'punct']
        assert nodeTypes ==  [1, 1, 1, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 1]
        
    '''