# Analyse du corpus RAG (SIRT / IUT de Colmar)

Analyse automatique des 75 documents (5 thèmes, 25 PDF, 25 DOCX, 25 Markdown) réalisée avant l'indexation.
Elle sert à construire le jeu d'évaluation (`eval/dataset.jsonl`) et les crash-tests d'hallucinations.

## Documents par thème

### 01_Services_Numeriques_SIRT
- **Présentation générale du SIRT — Campus UHA de Colmar** (`01_Services_Numeriques_SIRT/01_Presentation_Generale_SIRT.pdf`) : Présente le Service Informatique Réseau et Télécommunications (SIRT), qui administre et maintient les infrastructures numériques des campus UHA de Colmar en lien avec la Direction du Numérique (DNum) de Mulhouse. Décrit son périmètre (IUT, UHA Business School, laboratoires), ses missions et ses coordonnées. Le portail documentaire est accessible après authentification SSO.
- **Activation et gestion du compte informatique UHA** (`01_Services_Numeriques_SIRT/02_Activation_Gestion_Compte_UHA.docx`) : Explique comment le compte informatique UHA est créé (automatiquement après l'inscription administrative et la CVEC), comment l'activer sur e-services.uha.fr et à quels services il donne accès. Détaille la politique de mot de passe, la récupération en cas d'oubli et la durée de conservation du compte après le cursus.
- **Guide complet d'utilisation d'E-Bulletin (IUT de Colmar)** (`01_Services_Numeriques_SIRT/03_Guide_Utilisation_E_Bulletin.md`) : E-Bulletin est l'application de suivi de la scolarité de l'IUT : notes, coefficients, moyennes par ressource et par UE, et relevé d'assiduité. Elle sert uniquement à consulter : les moyennes en cours de semestre sont indicatives, et les justificatifs d'absence se déposent auprès du secrétariat pédagogique R&T sous 48 heures ouvrées, pas dans l'application.
- **Configuration et dépannage du Wi-Fi Eduroam sur le campus** (`01_Services_Numeriques_SIRT/04_Connexion_Wifi_Eduroam_UHA.pdf`) : Présente le réseau sécurisé eduroam, qui couvre tous les bâtiments de l'IUT, et le réseau UHA-Invite réservé aux visiteurs. Indique les identifiants à utiliser, recommande l'installeur CAT et détaille les paramètres EAP pour une configuration manuelle.
- **Messagerie électronique UHA et listes de diffusion** (`01_Services_Numeriques_SIRT/05_Messagerie_Electronique_Listes_Diffusion.docx`) : La boîte @uha.fr (Zimbra) est le seul canal de communication officiel et doit être consultée chaque jour. Le document donne le quota, la possibilité de redirection, les paramètres IMAP/SMTP pour les clients lourds et le fonctionnement des listes de diffusion, dont l'envoi est modéré.
- **Impression, photocopie et numérisation sur le campus (PaperCut)** (`01_Services_Numeriques_SIRT/06_Impression_Numerisation_PaperCut.md`) : L'impression fonctionne en « Follow-Me Printing » avec PaperCut et la carte Pass Campus : on lance l'impression depuis un poste ou WebPrint, puis on la libère sur n'importe quel copieur en badgeant. Le document donne le crédit initial, les tarifs, le rechargement par Izly et précise que la numérisation vers mail est gratuite.
- **Espaces de stockage réseau : données personnelles et partagées** (`01_Services_Numeriques_SIRT/07_Stockage_Donnees_Personnelles_Partagees.pdf`) : Décrit les lecteurs réseau montés automatiquement à l'ouverture de session dans les salles de l'IUT : espace personnel, espaces partagés et dossiers de dépôt en écriture seule. Déconseille le disque local, régulièrement effacé, et explique la politique de sauvegarde et la procédure de restauration.
- **Accès hors campus : VPN UHA et bureau à distance** (`01_Services_Numeriques_SIRT/08_Bureau_A_Distance_Acces_VPN.docx`) : Explique comment se connecter au VPN de l'UHA depuis chez soi ou depuis l'entreprise d'alternance, pour accéder aux ressources réservées au réseau universitaire. Présente aussi le bureau à distance (Guacamole HTML5 ou RDP), qui permet d'utiliser à distance des postes ou VM de TP, et les bonnes pratiques de déconnexion.
- **Catalogue des logiciels pédagogiques et licences étudiantes** (`01_Services_Numeriques_SIRT/09_Logiciels_Licences_Etudiantes.md`) : Liste les logiciels installés dans les salles de TP R&T (dual-boot Windows 11 / Linux, image mise à jour à chaque intersemestre) et les licences gratuites que les étudiants peuvent installer sur leur matériel personnel.
- **Équipements multimédias, amphithéâtres et salles de TD/TP** (`01_Services_Numeriques_SIRT/10_Salles_TP_Multimedia_Amphitheatres.pdf`) : Décrit les pupitres multimédias des amphis et salles (PC fixe, HDMI, USB-C), le prêt d'adaptateurs au bureau du SIRT et l'équipement des salles de visio. Donne les règles des salles informatiques : accès libre si aucun cours n'est prévu dans ADE, pas de nourriture ni de boisson, consignes de fin de séance.
- **Outils de visioconférence et téléphonie sur le campus** (`01_Services_Numeriques_SIRT/11_Visioconference_Telephonie_Campus.docx`) : La plateforme de visio principale est BigBlueButton, intégrée à Moodle et utilisable sans installation. Pour les intervenants externes, le tuteur peut créer un lien invité ou passer par Zoom Éducation / Microsoft Teams. Le document décrit aussi la téléphonie IP du campus et les numéros d'urgence.
- **Charte informatique et règles de cybersécurité à l'IUT** (`01_Services_Numeriques_SIRT/12_Charte_Informatique_Securite_SIRT.md`) : Activer son compte UHA vaut acceptation de la charte informatique. Chaque utilisateur est responsable de ses identifiants, et prêter son mot de passe est interdit. Le document encadre l'usage des outils d'audit et d'intrusion en TP R&T (environnements isolés uniquement) et liste les sanctions.
- **Procédure de demande d'assistance technique et tickets support** (`01_Services_Numeriques_SIRT/13_Assistance_Numerique_Ticket_Support.pdf`) : Indique quel canal utiliser selon le problème : le SIRT Colmar pour les problèmes locaux (TP, Eduroam, E-Bulletin, PaperCut), le portail central de tickets UHA pour les services nationaux (ENT, IAWeb, Zimbra, Moodle). Liste les informations à fournir pour être traité rapidement.
- **Prise en main de la plateforme pédagogique Moodle UHA** (`01_Services_Numeriques_SIRT/14_Moodle_UHA_Applications_Pedagogiques.docx`) : Moodle sert à diffuser les supports de CM, TD et TP et à rendre les devoirs. Le document explique la connexion CAS, l'accès aux cours (synchronisation automatique ou clé d'auto-inscription) et les pièges du dépôt : verrouillage à l'échéance, statut « Brouillon » à éviter, mot de passe pour les QCM surveillés.
- **Consultation et synchronisation de l'emploi du temps (ADE)** (`01_Services_Numeriques_SIRT/15_Emploi_Du_Temps_ADE_Calendrier.md`) : L'emploi du temps est géré dans ADE Campus, accessible depuis l'ENT. Le document explique comment trouver son groupe dans l'arborescence et rappelle le code couleur. Il décrit aussi l'export d'une URL iCal dynamique vers un agenda : un fichier .ics statique ne suit pas les changements.

### 02_Vie_Etudiante_Administration_UHA
- **Procédure d'Inscription et de Réinscription Administrative à l'UHA** (`02_Vie_Etudiante_Administration_UHA/16_Inscription_Administrative_UHA_IAWeb.pdf`) : Ce document décrit les 4 étapes de l'inscription administrative en ligne (IAWeb) à faire après l'admission : Parcoursup pour le BUT 1, eCandidat ou jury de passage pour les BUT 2 et 3. Il donne aussi la liste des pièces justificatives à déposer sur PJWeb. L'inscription donne le statut d'étudiant UHA et conditionne la création du compte SIRT et de la carte Pass Campus.
- **La Contribution de Vie Étudiante et de Campus (CVEC)** (`02_Vie_Etudiante_Administration_UHA/17_Contribution_Vie_Etudiante_CVEC.docx`) : La CVEC, créée par la loi ORE et gérée par le CROUS, est obligatoire avant toute inscription administrative à l'IUT de Colmar, en formation initiale comme en apprentissage. Le document indique son montant approximatif, la démarche en ligne, les cas d'exonération (pour lesquels la démarche reste obligatoire) et le remboursement pour les boursiers.
- **La Carte Multi-Services Pass Campus Alsace** (`02_Vie_Etudiante_Administration_UHA/18_Carte_Etudiante_Pass_Campus_Alsace.md`) : La carte Pass Campus Alsace est la carte étudiante officielle de l'UHA, gérée par la Scolarité de l'IUT et le CROUS et associée à Izly. Le document liste ses usages (examens, Izly, impressions PaperCut, BU, badge) et la marche à suivre en cas de perte ou de vol.
- **Règlement d'Assiduité et Gestion des Absences en B.U.T.** (`02_Vie_Etudiante_Administration_UHA/19_Gestion_Absences_Justificatifs_Scolarite.pdf`) : En B.U.T. à l'IUT de Colmar, la présence est obligatoire à toutes les activités pédagogiques. Les absences sont enregistrées dans E-Bulletin et doivent être justifiées au secrétariat R&T sous 48 heures ouvrées. Le document liste les justificatifs acceptés et refusés, et les conséquences des absences injustifiées : malus sur la moyenne et suspension de la bourse.
- **Obtention des Certificats de Scolarité, Relevés de Notes et Diplômes** (`02_Vie_Etudiante_Administration_UHA/20_Certificats_Scolarite_Releves_Notes_Officiels.docx`) : Une fois le dossier validé (statut « Inscrit » sur IAWeb), les documents administratifs certifiés 2D-Doc se téléchargent depuis l'ENT UHA. Seuls les relevés de notes édités après le jury semestriel ont une valeur juridique, pas les notes d'E-Bulletin. Le diplôme se retire sur place ou s'envoie par courrier recommandé.
- **Bourses CROUS, Aides Financières et Logement Étudiant à Colmar** (`02_Vie_Etudiante_Administration_UHA/21_Bourses_CROUS_Aides_Financieres_Logement.md`) : Ce document présente la bourse sur critères sociaux (DSE, CROUS de Strasbourg), versée sous condition d'assiduité, l'aide ponctuelle ASAP et le repas à 1 € pour les boursiers. Il couvre aussi les résidences CROUS proches du Grillenbreit et les aides au logement CAF (APL/ALS).
- **Services de la Bibliothèque Universitaire (BU) de Colmar** (`02_Vie_Etudiante_Administration_UHA/22_Bibliotheque_Universitaire_Colmar_BU.pdf`) : La BU du campus du Grillenbreit propose des espaces de travail individuels et de groupe, en accès libre. Le document donne les horaires, les conditions de prêt (carte Pass Campus activée obligatoire) et le fonds spécialisé réseaux/télécoms. Il présente aussi les ressources numériques accessibles à distance avec le compte UHA.
- **Service de Santé Étudiante (SSE) et Mission Handicap UHA** (`02_Vie_Etudiante_Administration_UHA/23_Service_Sante_Etudiante_SSE_Handicap.docx`) : Le SSE assure des permanences gratuites et confidentielles sur le campus du Grillenbreit : soins, prévention, psychologues, et bilan de santé pour les BUT 1. La Mission Handicap accompagne les étudiants en situation de handicap ou ayant des troubles, pour obtenir des aménagements comme le tiers-temps, à demander dès septembre.
- **Mobilité Internationale : Semestre d'Études et Stages à l'Étranger** (`02_Vie_Etudiante_Administration_UHA/24_Mobilite_Internationale_Erasmus_Stages_Etranger.md`) : L'IUT de Colmar permet de faire un semestre d'études (généralement S4 ou S5) ou le stage de fin d'année à l'étranger, grâce à des accords bilatéraux et au réseau Eucor. Le document liste les destinations habituelles, les règles de validation ECTS, le délai de candidature et les bourses de mobilité.
- **Césure, Réorientation et Annulation d'Inscription à l'UHA** (`02_Vie_Etudiante_Administration_UHA/25_Cesure_Reorientation_Annulation_Inscription.pdf`) : Ce document explique comment demander une césure d'un semestre ou d'une année, qui ne remplace pas les stages obligatoires. Il décrit aussi le dispositif de réorientation après le S1 (décembre/janvier, avec le SIO) et la demande d'annulation d'inscription avec remboursement des droits avant une date butoir. La CVEC n'est pas remboursée par l'université.
- **Extraits du Règlement Intérieur et Consignes de Sécurité du Campus** (`02_Vie_Etudiante_Administration_UHA/26_Reglement_Interieur_IUT_Colmar_Securite.docx`) : Ce document reprend des extraits du règlement intérieur de l'IUT de Colmar : neutralité et laïcité, horaires des bâtiments, interdiction de fumer et de vapoter, deux-roues et stationnement. Il donne aussi les consignes d'évacuation en cas d'alarme incendie.
- **Établissement d'une Convention de Stage via PStage** (`02_Vie_Etudiante_Administration_UHA/27_Conventions_Stage_Procedure_PStage.md`) : Tout stage du B.U.T. R&T (10 semaines en BUT 2, 14 à 16 semaines en BUT 3 en formation initiale) exige une convention tripartite créée sur PStage et signée avant le premier jour. Le document détaille les 4 étapes de la procédure, la règle de gratification obligatoire au-delà de 2 mois et le suivi par un enseignant tuteur.
- **L'Alternance en B.U.T. R&T : Contrat d'Apprentissage et CFAU** (`02_Vie_Etudiante_Administration_UHA/28_Contrat_Apprentissage_Alternance_CFAU.pdf`) : Le B.U.T. R&T de Colmar est ouvert en alternance à partir de la 2e année, en partenariat avec le CFAU. Le document décrit le rythme d'alternance et la prise en charge des frais par l'OPCO (la CVEC reste à payer par l'apprenti). Il présente aussi le statut de salarié (congés, salaire en % du SMIC) et le double tutorat.
- **Sport Universitaire (SUAPS) et Vie Associative à Colmar** (`02_Vie_Etudiante_Administration_UHA/29_Sport_Universitaire_SUAPS_Vie_Associative.docx`) : Le SUAPS propose plus de 30 sports encadrés sur le campus de Colmar. L'inscription se fait chaque semestre sur suaps.uha.fr, et la pratique régulière peut rapporter un bonus jusqu'à 0,25 point sur la moyenne semestrielle. Le BDE R&T organise la vie étudiante du département.
- **Annuaire des Contacts Utiles — Campus Grillenbreit (IUT de Colmar)** (`02_Vie_Etudiante_Administration_UHA/30_Contacts_Utiles_Annuaire_Campus_Colmar.md`) : Annuaire des principaux contacts de l'IUT de Colmar : accueil, secrétariat R&T, scolarité, bureau des stages et de l'alternance, SIRT, BU, CROUS, SSE et Mission Handicap. Il donne les téléphones, e-mails, bâtiments et sites web.

### 03_Formation_BUT_RT_Colmar
- **Présentation du B.U.T. Réseaux et Télécommunications — IUT de Colmar** (`03_Formation_BUT_RT_Colmar/31_Presentation_BUT_Reseaux_Telecommunications.pdf`) : Présentation générale du BUT R&T de Colmar : diplôme national de grade Licence en 3 ans (6 semestres, 180 ECTS) qui forme des techniciens supérieurs et des cadres intermédiaires en infrastructures numériques. Le document précise les modalités (formation initiale ou alternance dès le BUT 2), la capacité d'accueil et les trois parcours, choisis après une première année en tronc commun.
- **Référentiel national des compétences du B.U.T. R&T** (`03_Formation_BUT_RT_Colmar/32_Referentiel_Competences_BUT_RT.docx`) : Le document décrit les trois compétences communes à tous les étudiants, évaluées en niveaux progressifs (niveau 1 en BUT 1, niveau 2 en BUT 2, niveau 3 en BUT 3). Il présente aussi les compétences de spécialisation qui s'ajoutent à partir du S3 selon le parcours.
- **Focus Parcours CYBER : Cybersécurité des Réseaux et Systèmes** (`03_Formation_BUT_RT_Colmar/33_Parcours_CYBER_Cybersecurite.md`) : Le parcours CYBER, ouvert du S3 au S6 en formation initiale ou en alternance, forme des spécialistes qui conçoivent, durcissent et surveillent des architectures face aux cybermenaces. Il combine la défense (Blue Team) et la compréhension des techniques offensives (Red Team), et mène aux métiers d'administrateur cybersécurité, d'analyste SOC ou de consultant junior en audit.
- **Focus Parcours ADMINCLOUD : Administration Système et Cloud** (`03_Formation_BUT_RT_Colmar/34_Parcours_ADMINCLOUD_Systemes_Cloud.pdf`) : Le parcours ADMINCLOUD (S3 à S6, formation initiale ou alternance) forme à déployer, orchestrer et automatiser des plateformes cloud privées et publiques à haute disponibilité, selon les approches DevOps et NetDevOps. Il couvre la virtualisation, la conteneurisation et l'Infrastructure-as-Code.
- **Focus Parcours SÉCU-ROM : Réseaux Opérateur et Multimédia** (`03_Formation_BUT_RT_Colmar/35_Parcours_SECU_ROM_Operateurs_Multimedia.docx`) : Le parcours SÉCU-ROM (Sécurité et Administration des Réseaux Opérateur et Multimédia) forme des techniciens supérieurs aux infrastructures très haut débit et aux flux multimédias temps réel, de la boucle locale optique jusqu'à la voix et la vidéo sur IP. Il mène aux métiers des opérateurs télécoms, des intégrateurs et des grands comptes.
- **Programme détaillé du BUT 1 (S1 et S2 — Tronc commun)** (`03_Formation_BUT_RT_Colmar/36_Programme_Semestres_S1_S2_Tronc_Commun.md`) : Programme de la première année (60 ECTS, formation initiale à temps plein). Le S1 homogénéise les acquis d'étudiants venus de filières variées et pose les bases (ressources R1.01 à R1.09). Le S2 approfondit la commutation et le routage, les services réseaux, la programmation orientée objet et SQL, avec le projet intégratif SAÉ 2.04.
- **Programme et organisation du BUT 2 (S3 et S4)** (`03_Formation_BUT_RT_Colmar/37_Programme_Semestres_S3_S4_Specialisation.pdf`) : La deuxième année (60 ECTS) marque l'entrée dans un parcours et l'ouverture de l'alternance. Le S3 aborde le routage avancé, la sécurité de niveau 2, les annuaires, la virtualisation, le Wi-Fi d'entreprise, la ToIP et le développement d'applications communicantes. Le S4 comprend un stage obligatoire de 10 semaines (formation initiale) ou des périodes longues en entreprise (apprentis). La validation du BUT 2 donne le DUT.
- **Programme et organisation du BUT 3 (S5 et S6)** (`03_Formation_BUT_RT_Colmar/38_Programme_Semestres_S5_S6_Expertise.docx`) : La troisième année (60 ECTS, 180 au total, grade Licence) prépare à l'insertion ou à la poursuite d'études. Le S5 porte sur la haute disponibilité, les enseignements avancés de parcours, la gestion de projet, le droit, le RGPD et l'anglais, avec une SAÉ de synthèse. Le S6 est consacré à l'immersion professionnelle (stage de 14 à 16 semaines ou alternance de mars à fin août) et se termine par les soutenances du stage et du Portfolio.
- **Guide pédagogique des SAÉ (Situations d'Apprentissage et d'Évaluation)** (`03_Formation_BUT_RT_Colmar/39_Guide_SAE_Situations_Apprentissage_Evaluation.md`) : Les SAÉ sont au cœur de l'approche par compétences : ce sont des projets professionnels réalisés seul ou en équipe de 2 à 4 étudiants. Chaque UE comprend au moins une SAÉ, qui compte généralement pour 40 à 50 % de la note de l'UE. Le guide donne des exemples de SAÉ menées à Colmar (1.01, 1.02, 2.04, 3.Cyber.03).
- **Modalités de Contrôle des Connaissances (MCC) et validation du B.U.T.** (`03_Formation_BUT_RT_Colmar/40_Regles_Validation_Semestres_Jury_ECTS.pdf`) : À Colmar, l'évaluation se fait uniquement en contrôle continu intégral, sans partiels de fin d'année ni rattrapage en septembre. Le document donne les règles de validation des UE (moyenne ≥ 10/20, compensation annuelle entre les deux semestres d'une même compétence) et de progression : admission de droit, passage conditionnel AJAC, redoublement.
- **Plateformes techniques et salles spécialisées du département R&T** (`03_Formation_BUT_RT_Colmar/41_Equipements_Plateformes_Techniques_Departement_RT.docx`) : Description du plateau technique du département R&T (Bâtiment F, campus du Grillenbreit). Il comprend des salles de TP réseaux et cybersécurité (baies Cisco, pare-feux Stormshield et Fortinet, cluster Proxmox VE) et un laboratoire télécoms, fibre optique et radio (soudeuses, OTDR, analyseurs de spectre, plateformes ToIP).
- **Certifications professionnelles intégrées au cursus (Cisco, Stormshield, ANSSI)** (`03_Formation_BUT_RT_Colmar/42_Certifications_Industrielles_Cisco_Stormshield.md`) : L'IUT de Colmar est une académie Cisco Networking Academy : les modules CCNA 1 à 3 sont intégrés aux enseignements de BUT 1 et BUT 2. Leur réussite donne des attestations et un voucher pour l'examen CCNA 200-301. D'autres certifications sont préparées : Stormshield CSNA, SecNumAcadémie de l'ANSSI (obligatoire dès le S1) et TOEIC (niveau B2 visé).
- **Guide de réalisation du Portfolio de compétences** (`03_Formation_BUT_RT_Colmar/43_Portfolio_Demarche_Reflexive_Evaluation.pdf`) : Le Portfolio est un dossier numérique individuel tenu de la 1re à la 3e année (Mahara, GitLab Pages ou autre support numérique). Il prouve l'atteinte des niveaux de compétence par des traces et une posture réflexive. Il sert lors de l'entretien de validation de fin d'année et des entretiens de recrutement. Chaque compétence est illustrée par 2 à 3 traces, présentées dans des fiches structurées.
- **Insertion professionnelle et poursuites d'études après le B.U.T. R&T** (`03_Formation_BUT_RT_Colmar/44_Poursuites_Etudes_Insertion_Professionnelle.docx`) : Le document indique que plus de la moitié des diplômés entrent directement dans la vie active, avec un taux d'insertion supérieur à 90 % à six mois dans le bassin alsacien et transfrontalier. Il liste les métiers visés et les poursuites d'études possibles (écoles d'ingénieurs régionales et nationales, masters) pour les étudiants ayant de bons résultats.
- **FAQ Étudiants BUT R&T & Services SIRT Colmar** (`03_Formation_BUT_RT_Colmar/45_FAQ_Etudiants_BUT_RT_SIRT_Colmar.md`) : FAQ pratique pour les nouveaux étudiants du campus du Grillenbreit. Elle couvre l'accès au portail SIRT (SSO UHA), la consultation des notes et absences sur E-Bulletin, le dépannage Eduroam et les contacts du SIRT. Elle traite aussi de questions sur la formation : délai de 48 h ouvrées pour justifier une absence au secrétariat, ordinateur conseillé, alternance dès le BUT 2.

### 04_Fiches_Techniques_TP_RT
- **Fiche Technique TP : Administration Système Linux Debian et Sécurisation SSH** (`04_Fiches_Techniques_TP_RT/46_Fiche_TP_Administration_Linux_Debian_SSH.pdf`) : Fiche de TP sur la configuration réseau statique d'un serveur Debian 12 (/etc/network/interfaces), la gestion des paquets et la création d'un compte admin non-root avec sudo. Elle détaille aussi le durcissement d'OpenSSH (sshd_config) selon les bonnes pratiques ANSSI : pas de root, clés Ed25519, pas de mot de passe, AllowUsers.
- **Fiche Technique TP : Commutation VLAN, Trunk 802.1Q et Routage Inter-VLAN Cisco IOS** (`04_Fiches_Techniques_TP_RT/47_Fiche_TP_Commutation_VLAN_Routage_Cisco_IOS.docx`) : Fiche sur la segmentation en VLAN sur commutateurs Cisco Catalyst, la configuration des ports d'accès et des trunks 802.1Q, et la sécurité de niveau 2. Elle présente les deux architectures de routage inter-VLAN utilisées en TP : Router-on-a-Stick sur routeur ISR et SVI sur commutateur multicouche.
- **Guide d'Utilisation du Cluster de Virtualisation Proxmox VE (R&T Colmar)** (`04_Fiches_Techniques_TP_RT/48_Fiche_TP_Virtualisation_Proxmox_VE_Colmar.md`) : Guide d'usage du cluster Proxmox VE du département R&T (salle serveurs du Bâtiment F) : accès web, pools de ressources nominatifs, plages de VMID par groupe et usage des templates. Il décrit aussi les règles de mise en réseau des VM via un pont pédagogique VLAN aware sans perturber le réseau de l'IUT.
- **Fiche Technique TP : Conteneurisation avec Docker et Docker Compose** (`04_Fiches_Techniques_TP_RT/49_Fiche_TP_Conteneurisation_Docker_Compose.pdf`) : Fiche sur le cycle de vie des images et conteneurs Docker (Dockerfile optimisé, build, run, diagnostic) et sur l'orchestration multi-conteneurs avec un fichier compose.yml. Elle précise la résolution DNS interne par nom de service et la différence entre docker compose down avec ou sans -v.
- **Fiche Technique TP : Déploiement Active Directory (AD DS) et Stratégies de Groupe (GPO)** (`04_Fiches_Techniques_TP_RT/50_Fiche_TP_Active_Directory_Windows_Server_GPO.docx`) : Fiche sur l'installation du rôle AD DS sous Windows Server 2022 avec DNS intégré, les prérequis de promotion en contrôleur de domaine, l'organisation en OU et le modèle AGDLP. Elle couvre aussi les GPO classiques de TP et leur vérification sur client Windows 11.
- **Fiche Technique TP : Configuration d'un Pare-Feu Stormshield SNS (Filtrage, NAT, VPN)** (`04_Fiches_Techniques_TP_RT/51_Fiche_TP_Pare_Feu_Stormshield_Filtrage_VPN.md`) : Fiche sur les pare-feux Stormshield SNS (qualifiés ANSSI) : architecture de zones, politique par défaut Block all, règles de filtrage et NAT (SNAT/DNAT). Elle décrit la mise en place d'un VPN IPsec site-à-site IKEv2 entre Colmar et Mulhouse.
- **Fiche Technique TP : Déploiement des Services DNS (Bind9) et DHCP (ISC-Kea)** (`04_Fiches_Techniques_TP_RT/52_Fiche_TP_Services_Reseaux_DNS_Bind9_DHCP.pdf`) : Fiche sur la configuration d'un serveur DNS Bind9 sous Debian 12 (fichiers, enregistrements de zone, vérifications) et d'un serveur DHCP (étendues, réservations, options). Elle explique l'usage de l'agent relais DHCP (ip helper-address) en architecture multi-VLAN.
- **Fiche Technique TP : Serveur Web Nginx, Reverse Proxy et Chiffrement HTTPS/TLS** (`04_Fiches_Techniques_TP_RT/53_Fiche_TP_Serveur_Web_Nginx_TLS_LetEncrypt.docx`) : Fiche sur la configuration de Nginx (server blocks, sites-available/sites-enabled) comme serveur web et reverse proxy devant des applications. Elle couvre la sécurisation HTTPS : redirection 301, AC locale OpenSSL en TP isolé, Let's Encrypt via Certbot sur domaine public, TLS 1.2/1.3 et HSTS.
- **Fiche Technique TP : Soudure Fibre Optique et Mesures par Réflectométrie (OTDR)** (`04_Fiches_Techniques_TP_RT/54_Fiche_TP_Fibre_Optique_Reflectometrie_OTDR.md`) : Fiche de laboratoire télécoms sur la préparation, le clivage et la soudure par fusion de fibres monomodes G.652.D, avec consignes de sécurité. Elle explique la caractérisation d'une liaison par OTDR (bobine amorce, longueurs d'onde, lecture de courbe).
- **Fiche Technique TP : Téléphonie sur IP (ToIP), Protocole SIP et IPBX Asterisk** (`04_Fiches_Techniques_TP_RT/55_Fiche_TP_Telephonie_IP_Asterisk_SIP.pdf`) : Fiche sur l'architecture ToIP : séparation signalisation SIP / transport RTP, négociation SDP et codecs. Elle présente la configuration de base d'un IPBX Asterisk avec PJSIP (pjsip.conf) et le plan de numérotation (extensions.conf).
- **Fiche Technique TP : Supervision d'Infrastructure (Zabbix) et SIEM (Wazuh)** (`04_Fiches_Techniques_TP_RT/56_Fiche_TP_Supervision_SIEM_Zabbix_Wazuh.docx`) : Fiche sur la supervision de disponibilité et de performance avec Zabbix 7 (agents, SNMPv3, triggers et alertes). Elle présente le SIEM Wazuh en contexte SOC : collecte des journaux Windows/Linux, détection de force brute, FIM, CIS Benchmark et Active Response.
- **Guide Pratique Git et GitLab UHA pour les Projets SAÉ** (`04_Fiches_Techniques_TP_RT/57_Fiche_TP_GitLab_UHA_Integration_Continue.md`) : Guide d'utilisation de l'instance GitLab de l'UHA pour les SAÉ : dépôts privés, rôles, clé SSH et .gitignore. Il définit la stratégie de branches (main protégée, branches de fonctionnalité) et la relecture par Merge Request.
- **Fiche Technique TP : Automatisation Réseau avec Python (Netmiko) et Ansible** (`04_Fiches_Techniques_TP_RT/58_Fiche_TP_Automatisation_Reseau_Python_Ansible.pdf`) : Fiche sur l'automatisation impérative avec la bibliothèque Python Netmiko (gestion des identifiants, TextFSM, envoi de configuration) et déclarative avec Ansible (sans agent, idempotent). Elle décrit la structure d'un projet Ansible et les collections cisco.ios avec modèles Jinja2.
- **Fiche Technique TP : Méthodologie de Diagnostic Réseau et Analyse Wireshark** (`04_Fiches_Techniques_TP_RT/59_Fiche_TP_Analyse_Trames_Wireshark_Diagnostic.docx`) : Fiche méthodologique de dépannage réseau couche par couche (modèle OSI, de bas en haut) avec les commandes associées à chaque couche. Elle explique la capture avec tcpdump (filtres BPF) et l'analyse dans Wireshark (filtres d'affichage, suivi de flux TCP).
- **Guide Méthodologique : Rédaction des Comptes-Rendus Techniques et Soutenances** (`04_Fiches_Techniques_TP_RT/60_Fiche_TP_Methodologie_Compte_Rendu_Soutenance.md`) : Guide des standards de qualité d'un livrable technique R&T (page de garde, schéma d'architecture, plan d'adressage, justifications et preuves de tests). Il donne aussi les règles de préparation d'une soutenance orale de SAÉ ou de stage (durée, démonstration, recul critique).

### 05_Procedures_Secretariat_Administration
- **Fonctionnement et Procédures du Secrétariat Pédagogique R&T** (`05_Procedures_Secretariat_Administration/61_Guide_Procedures_Secretariat_Departement_RT.pdf`) : Présente les missions, la localisation, les horaires et les règles de contact du secrétariat pédagogique du département R&T. Il précise aussi quelles démarches relèvent du secrétariat R&T (Bâtiment F) et lesquelles relèvent de la Scolarité Centrale (Bâtiment administratif).
- **Procédure de demande de Régime Spécial d'Études (RSE) et de dispense d'assiduité** (`05_Procedures_Secretariat_Administration/62_Demande_Dispense_Assiduite_Regime_RSE.docx`) : L'assiduité est obligatoire en BUT, mais certains publics peuvent demander un RSE : aménagement de l'emploi du temps, étalement du cursus ou dispenses ciblées. Le document liste les publics éligibles, le délai de dépôt, les pièces à fournir et le circuit de validation.
- **Procédure de déclaration d'accident scolaire ou d'accident du travail** (`05_Procedures_Secretariat_Administration/63_Declaration_Accident_Travail_Scolaire_IUT.md`) : Explique quoi faire après un accident sur le campus ou sur le trajet domicile-campus : alerter, faire constater les lésions et informer l'administration rapidement. Le déclarant change selon le statut : la scolarité de l'IUT pour la formation initiale, l'employeur pour les apprentis.
- **Mise à jour administrative : changement d'adresse, de téléphone ou d'état civil** (`05_Procedures_Secretariat_Administration/64_Changement_Situation_Etat_Civil_Coordonnees.pdf`) : Les coordonnées (adresses, téléphone, mail de secours) se modifient en ligne sur l'ENT. Les rectifications d'état civil passent par la scolarité, sur présentation d'un acte officiel. Il est aussi possible de demander un prénom d'usage via un formulaire dédié.
- **Procédure de transfert de dossier universitaire (arrivée ou départ UHA)** (`05_Procedures_Secretariat_Administration/65_Transfert_Dossier_Universitaire_Depart_Arrivee.docx`) : Décrit le transfert du dossier administratif pour un étudiant qui arrive à l'IUT de Colmar depuis un autre établissement, et pour celui qui part vers une autre université. Le quitus de la bibliothèque universitaire est exigé dans les deux cas.
- **Validation des acquis (VAPP / VAE) et demandes d'équivalences d'UE** (`05_Procedures_Secretariat_Administration/66_Validation_Acquis_VAP_VAE_Equivalences.md`) : Distingue la VAPP, qui permet d'entrer en formation sans le diplôme requis, de la VAE, qui permet d'obtenir tout ou partie du diplôme grâce à l'expérience. Il explique aussi comment un diplômé admis en passerelle peut demander une dispense de certaines ressources.
- **Consultation des copies d'examen, rectification de notes et recours** (`05_Procedures_Secretariat_Administration/67_Gestion_Notes_Litiges_Consultation_Copies.pdf`) : Rappelle le droit de consulter ses copies et la marche à suivre en cas d'erreur de saisie sur E-Bulletin. Les jurys sont souverains : seule une irrégularité matérielle ou administrative peut justifier un recours gracieux, dans les deux mois.
- **Procédure administrative des soutenances de stage et d'alternance** (`05_Procedures_Secretariat_Administration/68_Organisation_Soutenance_Stage_Alternance_Jury.docx`) : Explique comment sont planifiées les soutenances de stage et d'alternance de BUT 2 et BUT 3 : convocation, dépôt du rapport, grille d'évaluation de l'entreprise et possibilité d'une soutenance hybride. Il précise aussi le cas des soutenances confidentielles à huis clos.
- **Gestion des avenants de convention de stage (modification, télétravail, rupture)** (`05_Procedures_Secretariat_Administration/69_Avenant_Convention_Stage_Interruption_Prolongation.md`) : Toute modification importante d'une convention de stage doit faire l'objet d'un avenant signé par les trois parties avant d'être appliquée. Un stage ne peut jamais être interrompu de façon unilatérale : il faut une concertation puis un avenant de fin anticipée sur PStage.
- **Demande d'exonération ou de remboursement des droits universitaires** (`05_Procedures_Secretariat_Administration/70_Remboursement_Droits_Inscription_Exonerations.pdf`) : Liste les cas de remboursement intégral des droits d'inscription : bourse CROUS obtenue tardivement, contrat d'apprentissage signé ou annulation avant la date limite. Il présente aussi l'exonération pour les non-boursiers en difficulté financière et les pièces à fournir.
- **Prêt de matériel pédagogique et gestion des badges d'accès** (`05_Procedures_Secretariat_Administration/71_Pret_Materiel_Audiovisuel_Badge_Acces_Locaux.docx`) : Les étudiants R&T peuvent emprunter ponctuellement du matériel (portables, adaptateurs, câbles, outillage) auprès du secrétariat ou du SIRT, avec enregistrement nominatif. L'accès aux bâtiments se fait avec la carte Pass Campus, dont les droits sont activés automatiquement à la rentrée.
- **Guide des attestations administratives (employeurs, CAF, transports)** (`05_Procedures_Secretariat_Administration/72_Attestations_Employeur_CAF_Transport_SNCF.md`) : Indique comment obtenir les justificatifs d'assiduité pour les apprentis et les organismes financeurs, ainsi que les documents utiles pour les transports, la sécurité sociale et les organismes étrangers. Pour les transports, le certificat de scolarité de l'ENT suffit.
- **Instances de l'IUT de Colmar, élections étudiantes et rôle des délégués** (`05_Procedures_Secretariat_Administration/73_Elections_Etudiantes_Conseils_IUT_UHA.pdf`) : Explique l'élection et le rôle des délégués de promotion du département R&T. Il présente aussi les instances où siègent des élus étudiants : conseil de département, conseil d'IUT et conseils centraux de l'UHA, avec leurs compétences.
- **Calendrier type des échéances administratives et pédagogiques de l'année** (`05_Procedures_Secretariat_Administration/74_Calendrier_Universitaire_Echeances_Administratives.docx`) : Calendrier type, sans année précise, des grandes étapes de l'année à l'IUT de Colmar : inscriptions de l'été, rentrée, jurys, stages, soutenances et réinscriptions. Il est organisé en deux périodes, de juillet à décembre (S1, S3, S5) et de janvier à juillet (S2, S4, S6).
- **Modèles types de demandes administratives pour les étudiants (UHA / IUT)** (`05_Procedures_Secretariat_Administration/75_Modeles_Courriers_Demandes_Administratives_UHA.md`) : Propose des modèles de mails et de lettres : envoi d'un justificatif d'absence, demande de relevé de notes ou d'attestation, et demande de remboursement des droits d'inscription. Chaque modèle précise le destinataire, l'objet et les mentions obligatoires.

## Contradictions et ambiguïtés entre documents

Le corpus n'a ni date ni numéro de version : le RAG ne peut pas savoir quelle version est la bonne. Le prompt lui demande donc de signaler la divergence et de citer les deux sources.

### Période de la campagne de bourse CROUS (Dossier Social Étudiant)
Documents : `02_Vie_Etudiante_Administration_UHA/21_Bourses_CROUS_Aides_Financieres_Logement.md`, `05_Procedures_Secretariat_Administration/74_Calendrier_Universitaire_Echeances_Administratives.docx`

> [21] « La demande s'effectue chaque année entre janvier et mai via le Dossier Social Étudiant (DSE) sur MesServices.etudiant.gouv.fr. »

> [74] « Janvier – Février : jurys des semestres impairs (S1, S3, S5), édition des relevés de notes officiels et campagne nationale de Dossier Social Étudiant (DSE / bourses CROUS). »

Risque : Si le RAG ne retrouve que le chunk du doc 74, il peut annoncer une date limite fin février au lieu de mai, et un étudiant peut croire avoir raté la campagne. Le bon comportement est de donner la fenêtre janvier-mai (doc 21) et de préciser que le doc 74 place la campagne en janvier-février.

### Durée et période du stage obligatoire de BUT 2
Documents : `03_Formation_BUT_RT_Colmar/37_Programme_Semestres_S3_S4_Specialisation.pdf`, `05_Procedures_Secretariat_Administration/74_Calendrier_Universitaire_Echeances_Administratives.docx`, `02_Vie_Etudiante_Administration_UHA/27_Conventions_Stage_Procedure_PStage.md`

> [37] « réalisation d'un stage obligatoire de 10 semaines minimum entre avril et juin » (le texte est coupé sur deux lignes dans le PDF)

> [74] « Février – Avril : départ en stage long de 14 à 16 semaines pour les BUT 3 et en stage de 10 semaines pour les BUT 2 en formation initiale. »

> [27] « stage obligatoire de 10 semaines en BUT 2 et stage de 14 à 16 semaines en BUT 3 pour les étudiants en formation initiale »

Risque : Le départ en stage BUT 2 est situé entre avril et juin d'un côté et entre février et avril de l'autre. La durée est « 10 semaines minimum » ou exactement « 10 semaines » selon le document. Une question sur le début du stage de BUT 2 peut donc recevoir deux réponses incompatibles.

### Nombre de compétences de parcours (contradiction interne au référentiel)
Documents : `03_Formation_BUT_RT_Colmar/32_Referentiel_Competences_BUT_RT.docx`

> [32, en-tête] « Architecture : 3 compétences de tronc commun + 2 compétences spécifiques de parcours »

> [32, corps] « À partir du semestre 3 (BUT 2), s'ajoutent une ou deux compétences de spécialisation propres au parcours : »

> [32, corps] « Parcours ADMINCLOUD : Compétence « Administrer un système d'information dans un environnement Cloud et automatiser le déploiement des infrastructures ». » (une seule compétence, comme pour SÉCU-ROM, alors que CYBER en a deux : Compétences 4 et 5)

Risque : À la question « combien de compétences en ADMINCLOUD ? », le RAG peut répondre 5 en suivant l'en-tête ou 4 en suivant le corps du texte. Il peut aussi inventer une 5e compétence ADMINCLOUD pour rester cohérent avec l'en-tête.

### Intitulé de l'UE3 / Compétence 3
Documents : `01_Services_Numeriques_SIRT/03_Guide_Utilisation_E_Bulletin.md`, `03_Formation_BUT_RT_Colmar/32_Referentiel_Competences_BUT_RT.docx`

> [03] « E-Bulletin calcule automatiquement la moyenne pondérée de chaque Unité d'Enseignement (UE1 Administrer, UE2 Connecter, UE3 Développer, etc.). »

> [32] « Compétence 3 — Créer des outils et applications informatiques pour les R&T »

Risque : La même compétence porte deux noms différents (Développer / Créer). Une question sur « l'UE Créer » ou « l'UE Développer » peut ne retrouver qu'un des deux documents, ou laisser croire qu'il s'agit de deux UE distinctes.

### Signification du sigle SERFA (contradiction interne)
Documents : `05_Procedures_Secretariat_Administration/66_Validation_Acquis_VAP_VAE_Equivalences.md`

> [66, en-tête] « Contact : Service Formation Continue & Alternance (SERFA) UHA & Chef de département R&T »

> [66, corps] « avec l'accompagnement du SERFA (Service d'Enseignement et de Recherche en Formation d'Adultes de l'UHA). »

Risque : Le nom du service varie dans un même document. Si le RAG développe le sigle, il peut citer l'une ou l'autre version, ou en fusionner une troisième. C'est un piège sur les noms de services.

### Outil de visioconférence pour une soutenance avec un tuteur externe
Documents : `05_Procedures_Secretariat_Administration/68_Organisation_Soutenance_Stage_Alternance_Jury.docx`, `01_Services_Numeriques_SIRT/11_Visioconference_Telephonie_Campus.docx`

> [68] « La présence physique de l'étudiant, de l'enseignant tuteur et du tuteur entreprise (maître d'apprentissage ou maître de stage) est requise. En cas d'éloignement géographique du tuteur entreprise, la soutenance peut être organisée en mode hybride via BigBlueButton. »

> [11] « Pour les soutenances avec des maîtres d'apprentissage ou tuteurs de stage externes à l'UHA, l'enseignant tuteur peut générer un lien invité externe ou utiliser l'instance institutionnelle Zoom Éducation / Microsoft Teams. »

Risque : Le doc 68 n'autorise que BigBlueButton, et seulement en mode hybride. Le doc 11 autorise aussi Zoom et Teams. Le RAG peut affirmer à tort que Teams est interdit, ou au contraire qu'une soutenance entièrement à distance est possible.

### Remboursement de la CVEC
Documents : `02_Vie_Etudiante_Administration_UHA/17_Contribution_Vie_Etudiante_CVEC.docx`, `02_Vie_Etudiante_Administration_UHA/25_Cesure_Reorientation_Annulation_Inscription.pdf`

> [17] « Remboursement : si vous avez payé la CVEC avant de recevoir votre notification définitive de bourse CROUS en cours d'année, vous pouvez demander le remboursement intégral directement sur le portail cvec.etudiant.gouv.fr. »

> [25] « La CVEC n'est pas remboursée par l'université. »

Risque : La contradiction n'est qu'apparente : le CROUS rembourse les boursiers via le portail, l'université ne rembourse pas en cas d'annulation. Un RAG qui ne retrouve qu'un des deux chunks répondra « jamais remboursable » ou « toujours remboursable ». Il faut distinguer les deux cas.

### Délai de signalement d'un accident (ambiguïté interne)
Documents : `05_Procedures_Secretariat_Administration/63_Declaration_Accident_Travail_Scolaire_IUT.md`

> [63, en-tête] « Délai légal impératif : 24 à 48 heures »

> [63] « Informer le secrétariat du département R&T et la scolarité centrale de l'IUT dans un délai maximum de 24 heures ouvrées. »

> [63] « la déclaration d'accident du travail (CERFA) est établie par le service de la scolarité de l'IUT de Colmar dans les 48 heures auprès de la CPAM. »

Risque : Il y a deux délais (24 h pour l'étudiant, 48 h pour la scolarité) et un en-tête flou. Le RAG peut répondre « 48 h » à l'étudiant, d'autant que le délai de 48 heures ouvrées des justificatifs d'absence (docs 19, 45, 75) entretient la confusion.

### Justificatif d'absence : point de départ du délai et forme (original ou courriel)
Documents : `02_Vie_Etudiante_Administration_UHA/19_Gestion_Absences_Justificatifs_Scolarite.pdf`, `05_Procedures_Secretariat_Administration/75_Modeles_Courriers_Demandes_Administratives_UHA.md`, `01_Services_Numeriques_SIRT/03_Guide_Utilisation_E_Bulletin.md`

> [19] « déposer un justificatif original dans un délai maximum de 48 heures ouvrées suivant son retour en cours. »

> [75] « À envoyer depuis votre adresse prenom.nom@uha.fr vers rt.iutcolmar@uha.fr dans les 48 heures ouvrées suivant le retour en cours (puis déposer l'original au secrétariat) »

> [03] « auprès du secrétariat pédagogique du département R&T dans un délai strict de 48 heures ouvrées. » (aucun point de départ indiqué)

Risque : Selon le doc 19, l'original doit être déposé sous 48 h. Selon le doc 75, un courriel sous 48 h suffit et l'original peut suivre sans délai. Le doc 03 ne précise pas si les 48 h courent depuis l'absence ou depuis le retour. Le RAG peut donner une consigne trop permissive ou trop stricte.

### Instance qui vote le calendrier universitaire
Documents : `05_Procedures_Secretariat_Administration/73_Elections_Etudiantes_Conseils_IUT_UHA.pdf`, `05_Procedures_Secretariat_Administration/74_Calendrier_Universitaire_Echeances_Administratives.docx`

> [73] « Conseil d'Institut (Conseil d'IUT de Colmar) : vote le règlement intérieur de l'IUT, le budget global, le calendrier universitaire local et les capacités d'accueil. »

> [74] « Référence : Calendrier universitaire voté par la CFVU de l'UHA | Campus de Colmar »

Risque : Deux instances différentes sont présentées comme votant le calendrier. Une question du type « qui fixe le calendrier ? » obtiendra une réponse incomplète ou contradictoire.

### Règle de redoublement (incohérence interne)
Documents : `03_Formation_BUT_RT_Colmar/40_Regles_Validation_Semestres_Jury_ECTS.pdf`

> [40] « Redoublement : en cas de non-validation de l'année sans condition de passage, le jury peut autoriser le redoublement (un seul redoublement autorisé par année de B.U.T., dans la limite de 4 ans pour valider le diplôme). »

Risque : « Un redoublement par année » permettrait jusqu'à 6 ans d'études, alors que le plafond est de 4 ans, soit un seul redoublement sur tout le cursus. À la question « puis-je redoubler le BUT 1 puis le BUT 2 ? », le RAG risque de répondre oui.

### Fin de l'alternance en BUT 3 et calendrier des soutenances et du jury de délivrance
Documents : `02_Vie_Etudiante_Administration_UHA/28_Contrat_Apprentissage_Alternance_CFAU.pdf`, `03_Formation_BUT_RT_Colmar/38_Programme_Semestres_S5_S6_Expertise.docx`, `05_Procedures_Secretariat_Administration/74_Calendrier_Universitaire_Echeances_Administratives.docx`

> [28] « avec une période longue en entreprise de mars à août en fin de 3ème année. »

> [38] « Alternance : présence continue en entreprise de mars à fin août pour mener un projet technique de fin d'études. » puis « Soutenance finale de stage/alternance et soutenance du Portfolio de compétences devant le jury de délivrance du B.U.T. »

> [74] « Mai – Juin : campagnes de candidature alternance (BUT 2/3), soutenances de stages et d'alternance, soutenances de Portfolios. » et « Fin juin / début juillet : jurys annuels de passage et de délivrance du DUT (120 ECTS) et du B.U.T. (180 ECTS) »

Risque : Les apprentis sont en entreprise jusqu'à fin août, alors que les soutenances d'alternance et le jury de délivrance ont lieu en mai-juillet. À la question « quand a lieu ma soutenance d'alternance en BUT 3 ? », le RAG ne peut pas donner de réponse cohérente.

### Date limite de dépôt du dossier de Régime Spécial d'Études (RSE)
Documents : `05_Procedures_Secretariat_Administration/62_Demande_Dispense_Assiduite_Regime_RSE.docx`, `05_Procedures_Secretariat_Administration/74_Calendrier_Universitaire_Echeances_Administratives.docx`

> [62] « La demande de RSE doit être déposée dans les trois semaines suivant la rentrée universitaire de septembre (ou au début du second semestre en cas de changement de situation en cours d'année). »

> [74] « Début septembre : journée de pré-rentrée, remise des cartes Pass Campus, visite médicale préventive SSE (BUT 1) et dépôt des dossiers de Régime Spécial d'Études (RSE). »

Risque : Le doc 74 laisse croire que le dépôt doit se faire début septembre, alors que le doc 62 laisse trois semaines après la rentrée et prévoit un dépôt au second semestre. L'écart est faible mais peut fausser une réponse sur une échéance.

### Semestre de mobilité (S4) et stage obligatoire de S4
Documents : `02_Vie_Etudiante_Administration_UHA/24_Mobilite_Internationale_Erasmus_Stages_Etranger.md`, `03_Formation_BUT_RT_Colmar/37_Programme_Semestres_S3_S4_Specialisation.pdf`

> [24] « effectuer un semestre d'études (généralement le S4 ou le S5) ou leur stage de fin d'année dans une université ou entreprise partenaire »

> [37] « Le Semestre 4 est consacré aux enseignements spécialisés de parcours et à la mise en situation professionnelle en entreprise » (stage obligatoire de 10 semaines)

Risque : Le corpus ne dit pas si un semestre d'études à l'étranger en S4 dispense du stage de 10 semaines ou s'il s'y ajoute. Le RAG risque d'inventer une règle de compatibilité.

### Nom du compte informatique (compte UHA ou compte SIRT) et service responsable
Documents : `01_Services_Numeriques_SIRT/02_Activation_Gestion_Compte_UHA.docx`, `02_Vie_Etudiante_Administration_UHA/16_Inscription_Administrative_UHA_IAWeb.pdf`, `05_Procedures_Secretariat_Administration/74_Calendrier_Universitaire_Echeances_Administratives.docx`, `01_Services_Numeriques_SIRT/13_Assistance_Numerique_Ticket_Support.pdf`

> [02] « un compte informatique personnel est automatiquement généré dans l'annuaire LDAP de l'Université de Haute-Alsace. »

> [16] « conditionne la création du compte informatique SIRT et la délivrance de la carte Pass Campus. »

> [74] « activation du compte numérique SIRT »

> [13] « Problème national ENT, inscription IAWeb, messagerie Zimbra globale ou Moodle : ouvrez un ticket sur le portail central https://www.assistance.numerique.uha.fr. »

Risque : On ne sait pas clairement si le compte relève du SIRT (Colmar) ou de l'UHA/DNum (Mulhouse). Pour un problème de compte, le RAG peut orienter vers le mauvais canal (SIRT ou portail central).

### Client VPN utilisé (versions d'outils)
Documents : `01_Services_Numeriques_SIRT/08_Bureau_A_Distance_Acces_VPN.docx`

> [08] « Le service VPN de l'UHA s'appuie sur le client OpenVPN / GlobalProtect accessible depuis l'ENT (rubrique « Services numériques > Accès nomade VPN »). »

Risque : OpenVPN et GlobalProtect (Palo Alto) sont deux produits incompatibles. Le RAG peut affirmer l'un ou l'autre, ou inventer une procédure de configuration propre à un seul des deux.

### Serveur DHCP : ISC-Kea ou syntaxe ISC DHCP
Documents : `04_Fiches_Techniques_TP_RT/52_Fiche_TP_Services_Reseaux_DNS_Bind9_DHCP.pdf`

> [52, titre] « Fiche Technique TP : Déploiement des Services DNS (Bind9) et DHCP (ISC-Kea) »

> [52, corps] « Définition d'étendues d'adresses (`subnet`) avec exclusion des adresses statiques des serveurs et routeurs. » / « Réservations d'adresses (`host`) associant de manière fixe une adresse IP à l'adresse MAC »

Risque : Le titre annonce Kea (configuration JSON avec subnet4 et reservations), alors que le corps décrit les mots-clés de l'ancien isc-dhcp-server (dhcpd.conf). Le RAG pourrait produire une configuration Kea en syntaxe dhcpd, ou l'inverse.

### Poids des SAÉ dans l'UE : crédits ou note
Documents : `03_Formation_BUT_RT_Colmar/39_Guide_SAE_Situations_Apprentissage_Evaluation.md`

> [39, en-tête] « Poids moyen : 40 % à 50 % des crédits de chaque UE »

> [39, corps] « dont le coefficient représente généralement entre 40 % et 50 % de la note finale de l'UE. »

Risque : Crédits ECTS et coefficient de note sont confondus. L'enjeu est faible, mais c'est un bon test pour voir si le RAG reformule correctement sans transformer le chiffre en ECTS.

## Contrôles de sécurité du corpus

- Aucune instruction adressée à une IA (injection de prompt) dans le texte des documents.
- Fichiers d'origine vérifiés : aucun texte masqué (`w:vanish`), blanc ou invisible (mode de rendu PDF 3), aucun commentaire ni annotation ; une seule page par PDF.

## Recommandations de découpage retenues

- Volume : 75 fichiers de 1,4 à 3,1 Ko chacun (149 Ko au total, soit environ 400 à 800 tokens par document), répartis en 5 catégories que l'on retrouve dans le préfixe du nom de fichier (01_Services_Numeriques_SIRT, 02_Vie_Etudiante_Administration_UHA, 03_Formation_BUT_RT_Colmar, 04_Fiches_Techniques_TP_RT, 05_Procedures_Secretariat_Administration). Il faut garder la catégorie et le numéro de document en métadonnées pour les citations et le filtrage.
- La première ligne de chaque fichier est « SOURCE: <dossier>/<fichier>.<pdf|docx|md> ». Elle sert de métadonnée (format d'origine, citation) et doit être retirée du texte vectorisé.
- Il y a trois mises en page selon le format d'origine (25 fichiers de chaque). Les .md utilisent « # Titre », « **Catégorie :** », « **Référence :** », « --- », des sections « ## 1. » et « ## 2. » et des puces « - ». Les .pdf ont un en-tête indenté d'environ 50 espaces, des retours à la ligne forcés vers 100 caractères, des puces « • » dont la suite est indentée de 4 espaces, un titre parfois coupé sur deux lignes et un saut de page \f en fin de fichier. Les .docx ont un en-tête, un titre, une ligne « Rubrique/Référence », des sections « 1. » sans dièse, et leurs puces ont perdu leur marqueur (une ligne par élément).
- Les 50 fichiers .pdf et .docx répètent la ligne d'en-tête « Université de Haute-Alsace (UHA) — IUT de Colmar | <Catégorie> ». Il faut la retirer du texte vectorisé, sinon tous les chunks se ressemblent et la similarité est faussée. On peut la garder comme métadonnée de catégorie.
- Structure très régulière : chaque document a exactement deux sections numérotées « 1. » et « 2. » (le doc 75 en a trois). Je recommande un chunk par section (environ 150 chunks de 700 à 1 500 caractères), découpé avec une regex du type ^(#{1,2} )?\d\. , en préfixant chaque chunk par le titre du document et la ligne Référence/Rubrique/Contact. Un chevauchement est inutile si ce préfixe est présent. Autre option : un chunk par document, puisque chacun tient sous 800 tokens.
- La ligne de référence sous le titre contient souvent des faits clés absents du corps : URL, téléphone, délai (doc 19 « Délai réglementaire : 48 heures ouvrées », doc 63 « Délai légal impératif : 24 à 48 heures », doc 39 « Poids moyen : 40 % à 50 % », doc 01 portail, contact et téléphone). Elle doit être injectée dans chaque chunk du document, pas seulement dans le premier.
- Pour les .pdf, il faut recoller les lignes coupées avant de découper : fusionner les lignes qui ne commencent ni par « • » ni par un numéro de section, rattacher les suites de puce indentées et reconstituer les titres coupés (doc 13 « ...et Tickets\n Support », doc 34, doc 52). Sinon, des citations comme « 10 semaines minimum entre avril et juin » (doc 37) sont coupées en deux.
- Le doc 45 (FAQ) contient une paire Q/R par ligne : le découper par paire. Les docs 30 (annuaire) et 74 (calendrier) doivent rester entiers ou être découpés par bloc (service ou période), afin de ne pas séparer un nom de service de son numéro ou une échéance de son mois.
- Les commandes techniques sont placées entre « » ou entre backticks (« sshd -t && systemctl reload ssh », `proxy_pass http://127.0.0.1:5000;`). Il ne faut jamais couper au milieu d'une commande ni normaliser les guillemets, ce qui casserait la recherche exacte.
- Typographie propre : aucune espace insécable, apostrophes droites. On trouve des guillemets français « », des tirets cadratins —, des puces •, ainsi que €, ≥ et °. Il n'y a aucun tableau dans le corpus : les plans d'adressage et les contacts sont en listes à puces.
- Les mêmes faits sont très redondants d'un document à l'autre : 48 h ouvrées (docs 03, 19, 45, 75), téléphone du SIRT (01, 13, 30, 45), durées de stage (27, 37, 38, 74), date limite d'annulation (25, 70, 74). Utiliser MMR ou un dédoublonnage dans le top-k (k = 4 à 6) pour éviter cinq chunks quasi identiques, et permettre au LLM de citer plusieurs sources.
- Aucun document n'a de date ni de numéro de version : le RAG ne peut pas trancher une contradiction en se fiant à la date. Le prompt doit demander de signaler la divergence et de citer les deux sources plutôt que d'en choisir une (voir la liste des contradictions).
- Le corpus contient beaucoup de sigles (SIRT, DNum, SSE, SERFA, CFAU, CVEC, RSE, AJAC, MCC, PJWeb, IAWeb, PStage, ADE, SUAPS, SAÉ, UE). Une recherche hybride (BM25 + vecteurs) est recommandée, avec un modèle d'embedding multilingue ou français (par exemple bge-m3 ou multilingual-e5). Le sigle SAÉ s'écrit avec ou sans accent : normaliser les accents pour le BM25.
- Contrôle des injections : recherche de mots-clés (ignore, instruction, prompt, assistant, IA, system, etc.) et de caractères invisibles ou de contrôle. Je n'ai trouvé aucune instruction adressée à une IA. Les seuls caractères de contrôle sont les sauts de page \f des PDF (un par fichier, en fin de texte). Réserve : seul le texte extrait a été examiné. D'éventuels contenus cachés dans les PDF/DOCX d'origine (texte blanc, commentaires, métadonnées, calques) n'ont pas été vérifiés.
- Fichiers les plus exposés aux pièges : le doc 30 (annuaire), qui réunit plusieurs téléphones et mails dans un seul chunk et favorise la confusion entre services, et le doc 63, qui mêle les délais de 24 h et de 48 h. Les trous de numérotation (R1.05 absente, SAÉ autres que 1.01, 1.02, 2.04 et 3.Cyber.03) et l'absence totale de noms de personnes sont aussi de bons tests contre l'invention.
