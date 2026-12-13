# Check of 20 answers (basic_neutral_k5, development questions)

Is every statement supported by the cited article?

**Who checked:** a language model compared each answer with the article text. This is **not a human
or legal review**, and one model judging another can miss errors.

**Result:** yes 15, partly 4, no answer 1. No invented fact was found; the problems were dropped
conditions, one misattributed sentence, one self-contradiction and one empty answer.

## q001: How quickly must a company tell the data protection regulator after discovering that personal data has leaked?

[GDPR Art 33] General Data Protection Regulation (GDPR), Article 33: Notification of a personal data breach to the supervisory authority. 1. In the case of a personal data breach, the controller shall without undue delay and, where feasible, not later than 72 hours after having become aware of it, notify the personal data breach to the supervisory authority competent in accordance with Article 55, unless the personal data breach is unlikely to result in a risk to the rights and freedoms of natural persons.

Gold: GDPR:33

Supported: yes. Quoted from the article.

## q004: Below what age does a parent have to approve a child's consent for online services?

[GDPR Art 8] Member States may provide by law for a lower age for those purposes provided that such lower age is not below 13 years.

Gold: GDPR:8

Supported: yes. Supported, but omits that the default age is 16, so it does not answer well.

## q005: Can someone withdraw permission they previously gave for their data to be used?

Yes, according to the extracts, a data subject can withdraw their consent. This is covered in both the GDPR and the AIA:

- [GDPR Art 7] states that the data subject has the right to withdraw consent at any time.
- [AIA Art 60] also states that subjects can withdraw from testing at any time by revoking their informed consent.

Gold: GDPR:7

Supported: yes. The AI Act point is true but concerns real-world testing only, and was not asked.

## q013: What has to be recorded in the register of processing activities?

According to GDPR Art 30, the following information has to be recorded in the register of processing activities:

- The name and contact details of the controller and, where applicable, the joint controller, the controller's representative and the data protection officer [GDPR Art 30 1(a)].
- The purposes of the processing [GDPR Art 30 1(b)].
- A description of the categories of data subjects and of the categories of personal data [GDPR Art 30 1(c)].
- The categories of recipients to whom the personal data have been or will be disclosed, including recipients in third countries or international organisations [GDPR Art 30 1(d)].
- Where applicable, transfers of personal data to a third country or an international organisation, including the identification of that third country or international organisation and, in the case of transfers referred to in the second subparagraph of Article 49(1), the documentation of suitable safeguards [GDPR Art 30 1(e)].
- Where possible, the envisaged time limits for er

Gold: GDPR:30

Supported: yes. Cut off mid-list; processor records are missing.

## q014: When is an assessment of privacy risks required before starting a new kind of processing?

[GDPR Art 35] General Data Protection Regulation (GDPR), Article 35: Data protection impact assessment. 1. Where a type of processing in particular using new technologies, and taking into account the nature, scope, context and purposes of the processing, is likely to result in a high risk to the rights and freedoms of natural persons, the controller shall, prior to the processing, carry out an assessment of the impact of the envisaged processing operations on the protection of personal data.

Gold: GDPR:35

Supported: yes. Quoted from the article.

## q018: What is the largest fine for breaking the basic processing principles of data protection law?

[GDPR Art 83] The largest fine for breaking the basic processing principles of data protection law, as per the General Data Protection Regulation (GDPR), Article 83, is up to 20,000,000 EUR, or in the case of an undertaking, up to 4% of the total worldwide annual turnover of the preceding financial year, whichever is higher. This relates to infringements of the basic principles for processing, including conditions for consent, pursuant to Articles 5, 6, 7, and 9.

Gold: GDPR:83

Supported: yes

## q022: What technical and organisational safeguards should protect personal data?

[GDPR Art 32] [GDPR Art 89]

According to Article 32, the controller and the processor should implement appropriate technical and organisational measures to ensure a level of security appropriate to the risk. These measures include, but are not limited to, pseudonymisation and encryption of personal data, ensuring the ongoing confidentiality, integrity, availability, and resilience of processing systems and services, and regularly testing, assessing, and evaluating the effectiveness of these measures.

Article 89 also mentions that for processing personal data for archiving purposes in the public interest, scientific or historical research purposes, or statistical purposes, appropriate safeguards should be in place, including technical and organisational measures to ensure respect for the principle of data minimisation.

Gold: GDPR:32

Supported: yes

## q031: What investigative powers do data protection regulators have?

[GDPR Art 58] General Data Protection Regulation (GDPR), Article 58: Powers. 1. Each supervisory authority shall have all of the following investigative powers: (a) to order the controller and the processor, and, where applicable, the controller's or the processor's representative to provide any information it requires for the performance of its tasks; (b) to carry out investigations in the form of data protection audits; (c) to carry out a review on certifications issued pursuant to Article 42(7); (d) to notify the controller or the processor of an alleged infringement of this Regulation; (e) to obtain, from the controller and the processor, access to all personal data and to all information necessary for the performance of its tasks; (f) to obtain access to any premises of the controller and the processor, including to any data processing equipment and means, in accordance with Union or Member State procedural law.

Gold: GDPR:58

Supported: yes. Quoted from the article.

## q034: Who inside a financial firm is ultimately responsible for managing technology risk?

According to [DORA Art 5], the management body of the financial entity shall bear the ultimate responsibility for managing the financial entity’s ICT risk. Therefore, the ultimate responsibility for managing technology risk lies with the management body of the financial firm.

Gold: DORA:5

Supported: yes

## q035: How often must the technology risk framework of a financial entity be reviewed?

According to [DORA Art 6], the ICT risk management framework of financial entities, other than microenterprises, must be reviewed at least once a year. For microenterprises, the review can be periodic, and it must also occur upon the occurrence of major ICT-related incidents, and following supervisory instructions or conclusions derived from relevant digital operational resilience testing or audit processes. 

For microenterprises specifically, the extract states:
[DORA Art 6] ICT risk management framework shall be documented and reviewed at least once a year, or periodically in the case of microenterprises, as well as upon the occurrence of major ICT-related incidents, and following supervisory instructions or conclusions derived from relevant digital operational resilience testing or audit processes.

For non-microenterprises, the extract states:
[DORA Art 6] ICT risk management framework shall be documented and reviewed at least once a year.

Gold: DORA:6

Supported: partly. Attributes a sentence about non-microenterprises to the article that it does not contain.

## q037: Which criteria decide how serious a technology-related incident is?

[DORA Art 18] Digital Operational Resilience Act (DORA), Article 18: Classification of ICT-related incidents and cyber threats. 1. Financial entities shall classify ICT-related incidents and shall determine their impact based on the following criteria: (a) the number and/or relevance of clients or financial counterparts affected and, where applicable, the amount or number of transactions affected by the ICT-related incident, and whether the ICT-related incident has caused reputational impact; (b) the duration of the ICT-related incident, including the service downtime; (c) the geographical spread with regard to the areas affected by the ICT-related incident, particularly if it affects more than two Member States; (d) the data losses that the ICT-related incident entails, in relation to availability, authenticity, integrity or confidentiality of data; (e) the criticality of the services affected, including the financial entity’s transactions and operations; (f) the economic impact, in particular direct and indirect costs and losses, of the ICT-related incident in both absolute and relative terms.

Gold: DORA:18

Supported: yes. Quoted from the article.

## q043: What powers does the Lead Overseer have over a critical technology provider?

The Lead Overseer has several powers over a critical technology provider as outlined in Article 35 of the Digital Operational Resilience Act (DORA):

- To request all relevant information and documentation [DORA Art 35(a)];
- To conduct general investigations and inspections [DORA Art 35(b)];
- To request reports specifying actions taken or remedies implemented by the provider in relation to recommendations [DORA Art 35(c)];
- To issue recommendations on specific ICT security and quality requirements or processes [DORA Art 35(d)].

Gold: DORA:35

Supported: yes

## q050: What penalties can regulators impose on firms that break the finance resilience rules?

Based on [DORA Art 50], regulators can impose several types of penalties and remedial measures on firms that break the finance resilience rules. These include:

- Issuing an order to cease and desist from the breaching conduct and prevent its repetition.
- Ordering the temporary or permanent cessation of any practice or conduct deemed contrary to the regulation.
- Implementing measures, including pecuniary ones, to ensure compliance with legal requirements.
- Requiring the provision of existing data traffic records from telecommunication operators, if relevant to an investigation.
- Issuing public notices indicating the identity of the breaching entity and the nature of the breach.

These penalties are effective, proportionate, and dissuasive as per the regulation.

Gold: DORA:50

Supported: partly. Drops the conditions on obtaining telecom records (national law, reasonable suspicion).

## q068: How can a researcher report a software flaw in a coordinated way?

[NIS2 Art 12] Each Member State shall designate one of its CSIRTs as a coordinator for the purposes of coordinated vulnerability disclosure. The CSIRT designated as coordinator shall act as a trusted intermediary, facilitating, where necessary, the interaction between the natural or legal person reporting a vulnerability and the manufacturer or provider of the potentially vulnerable ICT products or ICT services, upon the request of either party. Member States shall ensure that natural or legal persons are able to report, anonymously where they so request, a vulnerability to the CSIRT designated as coordinator. The CSIRT designated as coordinator shall ensure that diligent follow-up action is carried out with regard to the reported vulnerability and shall ensure the anonymity of the natural or legal person reporting the vulnerability.

Gold: NIS2:12

Supported: yes. Quoted from the article.

## q091: Does synthetic media such as deepfakes need to be labelled?

[AIA Art 50] Deployers of an AI system that generates or manipulates image, audio or video content constituting a deep fake, shall disclose that the content has been artificially generated or manipulated. This obligation shall not apply where the use is authorised by law to detect, prevent, investigate or prosecute criminal offence. 

NOT COVERED

Gold: AIA:50

Supported: partly. The quote is right, but the answer then says NOT COVERED.

## q099: Can high-risk AI be tried out in real-world conditions before release?

Yes, high-risk AI can be tried out in real-world conditions before release. According to [AIA Art 60], providers or prospective providers may conduct testing of high-risk AI systems in real world conditions at any time before the placing on the market or the putting into service of the AI system on their own or in partnership with one or more deployers or prospective deployers.

Gold: AIA:60

Supported: partly. Drops the limit to Annex III systems and the conditions on testing.

## q103: What marking shows a high-risk AI system conforms to the rules?

CE marking. This is indicated in [AIA Art 48], which states that the CE marking shall be affixed to high-risk AI systems or their packaging/documentation to indicate conformity with the Regulation.

Gold: AIA:48

Supported: yes. Simplifies when the mark may go on packaging instead.

## q104: Can a person affected by a high-risk AI decision ask for an explanation?

[AIA Art 86] Artificial Intelligence Act, Article 86: Right to explanation of individual decision-making. 1. Any affected person subject to a decision which is taken by the deployer on the basis of the output from a high-risk AI system listed in Annex III, with the exception of systems listed under point 2 thereof, and which produces legal effects or similarly significantly affects that person in a way that they consider to have an adverse impact on their health, safety or fundamental rights shall have the right to obtain from the deployer clear and meaningful explanations of the role of the AI system in the decision-making procedure and the main elements of the decision taken.

Gold: AIA:86

Supported: yes. Quoted from the article.

## q106: Does a distributor become a provider if it substantially changes a high-risk system?

[AIA Art 25]

Gold: AIA:25

Supported: no answer. Only a citation, with nothing to check.

## q107: What must importers check before placing a high-risk AI system on the EU market?

[AIA Art 23] Importers must ensure that the high-risk AI system is in conformity with the Regulation by verifying the following before placing it on the market:

- The relevant conformity assessment procedure referred to in Article 43 has been carried out by the provider of the high-risk AI system.
- The provider has drawn up the technical documentation in accordance with Article 11 and Annex IV.
- The system bears the required CE marking and is accompanied by the EU declaration of conformity referred to in Article 47 and instructions for use.
- The provider has appointed an authorised representative in accordance with Article 22(1).

Gold: AIA:23

Supported: yes
