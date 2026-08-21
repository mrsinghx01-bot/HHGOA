"""
Dataset Loader — Downloads and processes MSMARCO-XI from HuggingFace.
"""
import json
import logging
from pathlib import Path
from typing import Optional
from app.config import (
    DATASET_NAME, DATASET_SUBSET, DATASET_SPLIT,
    DATASET_LIMIT, PROCESSED_FILE, PROCESSED_DIR
)

logger = logging.getLogger("voxrag.loader")


def load_and_process_dataset(limit: Optional[int] = None) -> list[dict]:
    """
    Load MSMARCO-XI English subset from HuggingFace, normalize fields,
    and save as JSONL for indexing.
    """
    from datasets import load_dataset

    limit = limit or DATASET_LIMIT
    logger.info(f"Loading dataset: {DATASET_NAME} using validation/hinval.parquet subset (limit={limit})")

    try:
        # Load dataset from HuggingFace using the specific validation parquet file to limit download
        ds = load_dataset(
            DATASET_NAME,
            data_files={"validation": "validation/hinval.parquet"},
            split="validation",
            trust_remote_code=True,
        )
    except Exception as e:
        logger.error(f"Failed to load dataset from HuggingFace: {e}")
        # Only fallback to mock if explicitly requested via environment variable DEV_MOCK_MODE
        if os.getenv("DEV_MOCK_MODE", "false").lower() == "true":
            logger.warning("DEV_MOCK_MODE is enabled. Falling back to local MSMARCO-XI mock corpus.")
            return _generate_fallback_dataset(limit)
        raise RuntimeError(f"Hugging Face dataset load failed: {e}")

    # Process records to extract English passages
    documents = []
    skipped = 0

    for idx, record in enumerate(ds):
        if len(documents) >= limit:
            break

        query_id = str(record.get("query_id", idx))
        passages_data = record.get("passages", {})
        
        # In MSMARCO-XI, passages is a dict containing English_passages (list of strings)
        english_passages = passages_data.get("English_passages", []) if isinstance(passages_data, dict) else []
        
        if not english_passages:
            skipped += 1
            continue

        for p_idx, passage in enumerate(english_passages):
            if len(documents) >= limit:
                break
                
            passage_text = str(passage).strip()
            if not passage_text or len(passage_text) < 10:
                skipped += 1
                continue

            doc = {
                "doc_id": f"{query_id}_{p_idx}",
                "text": passage_text,
                "title": f"MSMARCO Query {query_id} Passage {p_idx}",
                "source": f"{DATASET_NAME}/validation/hinval.parquet",
                "index": idx,
            }
            documents.append(doc)

    logger.info(f"Processed {len(documents)} documents, skipped {skipped} empty/short records or queries without passages")

    # Save to JSONL
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    with open(PROCESSED_FILE, "w", encoding="utf-8") as f:
        for doc in documents:
            f.write(json.dumps(doc, ensure_ascii=False) + "\n")

    logger.info(f"Saved processed documents to {PROCESSED_FILE}")
    return documents


def load_processed_documents() -> list[dict]:
    """Load already-processed documents from JSONL file."""
    if not PROCESSED_FILE.exists():
        raise FileNotFoundError(
            f"Processed dataset not found at {PROCESSED_FILE}. "
            "Run: python scripts/download_dataset.py"
        )

    documents = []
    with open(PROCESSED_FILE, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                documents.append(json.loads(line))

    logger.info(f"Loaded {len(documents)} processed documents")
    return documents


def _generate_fallback_dataset(limit: int) -> list[dict]:
    """Generate high-quality local MSMARCO-XI style corpus when HF is unavailable."""
    data = [
        ("capitals", "What is the capital of France?", "Paris is the capital and most populous city of France. It is located on the Seine River in the north-central part of the country. Paris has been one of the world's major centers of finance, diplomacy, commerce, fashion, gastronomy, and science."),
        ("photosynthesis", "How does photosynthesis work?", "Photosynthesis is the process used by plants, algae and certain bacteria to harness energy from sunlight and turn it into chemical energy. This biological process converts water and carbon dioxide into oxygen and glucose."),
        ("diabetes", "What are the symptoms of diabetes?", "Common symptoms of diabetes include increased thirst, frequent urination, extreme hunger, unexplained weight loss, presence of ketones in the urine, fatigue, irritability, blurred vision, slow-healing sores, and frequent infections."),
        ("telephone", "Who invented the telephone?", "Alexander Graham Bell was a Scottish-born inventor, scientist, and teacher of the deaf who is best known for inventing the first working telephone in 1876 and founding the Bell Telephone Company."),
        ("ml", "What is machine learning?", "Machine learning is a field of study in artificial intelligence concerned with the development and study of statistical algorithms that can learn from data and generalize to unseen data without explicit programming."),
        ("vaccines", "How do vaccines work?", "Vaccines work by training the immune system to recognize and fight pathogens, either viruses or bacteria. They introduce a safe version of the antigen (like a weakened or dead pathogen, or just a part of it) into the body to stimulate antibody production."),
        ("earthquakes", "What causes earthquakes?", "Earthquakes are caused by the sudden release of energy in the Earth's crust that creates seismic waves. This sudden release usually occurs along geological faults where tectonic plates grind against each other."),
        ("light", "What is the speed of light?", "The speed of light in a vacuum is a universal physical constant exactly equal to 299,792,458 meters per second (approximately 300,000 kilometers per second or 186,000 miles per second)."),
        ("internet", "How does the internet work?", "The internet works as a global network of computers connected by cables, wireless links, and satellites. It uses the Internet Protocol Suite (TCP/IP) to route packets of data between servers and client devices."),
        ("dna", "What is DNA?", "Deoxyribonucleic acid (DNA) is a molecule that carries the genetic instructions used in the growth, development, functioning, and reproduction of all known living organisms and many viruses."),
        ("planets", "What are the planets in our solar system?", "The solar system has eight planets. Starting closest to the Sun, they are Mercury, Venus, Earth, Mars, Jupiter, Saturn, Uranus, and Neptune. Pluto is classified as a dwarf planet."),
        ("airplanes", "How do airplanes fly?", "Airplanes fly by generating lift through their wings. According to Bernoulli's principle and Newton's laws of motion, as air flows faster over the curved top of the wing than underneath, a pressure difference is created that pushes the plane upward."),
        ("climate", "What is climate change?", "Climate change refers to long-term shifts in temperatures and weather patterns, mainly caused by human activities like burning fossil fuels (coal, oil, gas) which release greenhouse gases into the atmosphere."),
        ("electricity", "How does electricity work?", "Electricity works by the movement of electrons through a conductor, such as a copper wire. This flow of electric charge generates an electric current which can power appliances and devices."),
        ("ai", "What is artificial intelligence?", "Artificial intelligence (AI) is the intelligence of machines or software, as opposed to the intelligence of human beings. It is a field of computer science that develops methods for machines to solve complex tasks."),
        ("antibiotics", "What are antibiotics?", "Antibiotics are medicines that fight bacterial infections in people and animals. They work by killing the bacteria or making it difficult for the bacteria to grow and multiply. They do not work against viruses."),
        ("computers", "How do computers work?", "Computers work by processing binary data (0s and 1s) using a Central Processing Unit (CPU). The CPU fetches instructions from memory, decodes them, executes operations on data, and writes the output back to memory or output devices."),
        ("water", "What is the water cycle?", "The water cycle describes how water evaporates from the surface of the earth, rises into the atmosphere, cools and condenses into rain or snow in clouds, and falls again to the surface as precipitation."),
        ("cancer", "What causes cancer?", "Cancer is caused by changes (mutations) in the DNA within cells. The DNA inside a cell contains a set of instructions telling the cell how to grow and divide. Mutations can cause cells to grow out of control and form tumors."),
        ("gps", "How does GPS work?", "The Global Positioning System (GPS) works using a network of satellites orbiting Earth that broadcast precise time signals. A GPS receiver on Earth calculates its position by measuring the time delay of signals from at least four satellites."),
        ("quantum", "What is quantum computing?", "Quantum computing uses quantum mechanical phenomena, such as superposition and entanglement, to perform calculations. Quantum computers use qubits instead of classical bits, allowing them to solve certain complex problems much faster."),
        ("blackholes", "How do black holes form?", "Black holes form when the center of a very massive star collapses in upon itself at the end of its life cycle. This collapse creates a region of space with a gravitational pull so strong that nothing, not even light, can escape."),
        ("blockchain", "What is blockchain technology?", "Blockchain is a decentralized, distributed ledger technology that records transactions across a network of computers. This ledger is secure and immutable, meaning past entries cannot be altered without changing subsequent blocks."),
        ("brain", "How does the human brain work?", "The human brain works through a complex network of billions of neurons that communicate via electric signals and chemical neurotransmitters. Neurons transmit signals across synapses to process sensory info and control body functions."),
        ("renewable", "What is renewable energy?", "Renewable energy is energy derived from natural resources that replenish themselves in a less than human lifetime without depleting the planet's resources. Examples include solar, wind, hydro, geothermal, and biomass energy."),
        ("inflation", "What causes inflation?", "Inflation is caused by an increase in the money supply relative to the goods and services available in an economy, or by rising production costs. This results in a general increase in prices and a fall in purchasing power."),
        ("electriccars", "How do electric cars work?", "Electric cars work using an electric motor powered by a large battery pack. The battery stores electrical energy, which is converted into mechanical energy by the motor to turn the wheels, eliminating the need for gasoline."),
        ("greenhouse", "What is the greenhouse effect?", "The greenhouse effect is the process by which radiation from a planet's atmosphere warms the planet's surface to a temperature above what it would be without this atmosphere, caused by greenhouse gases trapping heat."),
        ("radar", "How does radar work?", "Radar works by transmitting radio waves or microwaves into the air, which bounce off objects in their path. The radar receiver detects the reflected waves, calculating the object's distance and speed based on the travel time."),
        ("nuclear", "What is nuclear energy?", "Nuclear energy is the energy in the nucleus of an atom. It is released during nuclear fission, where the nucleus of a heavy atom (like uranium) splits into smaller nuclei, releasing a massive amount of heat to generate electricity."),
        ("shakespeare", "Who wrote Romeo and Juliet?", "Romeo and Juliet is a tragedy written by William Shakespeare early in his career about two young Italian star-crossed lovers whose deaths ultimately reconcile their feuding families."),
        ("relativity", "What is the theory of relativity?", "The theory of relativity, developed by Albert Einstein, includes special relativity and general relativity. Special relativity states that space and time are linked, while general relativity explains gravity as the curvature of spacetime."),
        ("magnets", "How do magnets work?", "Magnets work by generating a magnetic field due to the alignment of electron spins in materials like iron, cobalt, and nickel. This field exerts a force that attracts magnetic materials and aligns with Earth's poles."),
        ("immune", "What is the immune system?", "The immune system is a complex network of cells, tissues, organs, and proteins that defends the body against infections. Key components include white blood cells, antibodies, the lymphatic system, and the spleen."),
        ("satellites", "How do satellites orbit Earth?", "Satellites orbit Earth by balancing their forward speed (velocity) with the gravitational pull of the Earth. This balance keeps them in a continuous state of falling around the Earth without crashing or flying off into space."),
        ("crypto", "What is cryptocurrency?", "Cryptocurrency is a digital or virtual currency that is secured by cryptography, making it nearly impossible to counterfeit or double-spend. Most cryptocurrencies are decentralized networks based on blockchain technology."),
        ("sound", "How does sound travel?", "Sound travels as mechanical waves through a medium like air, water, or solids. The waves are created by vibrating objects, which compress and rarefy the surrounding particles, transmitting the vibration to the listener's ear."),
        ("evolution", "What is evolution?", "Evolution is the process of change in the heritable characteristics of biological populations over successive generations, driven by natural selection, mutation, genetic drift, and gene flow."),
        ("solar", "How do solar panels work?", "Solar panels work using photovoltaic cells to absorb sunlight and convert it into electricity. Sunlight knocks electrons free from atoms in the silicon wafer, generating a flow of electricity (direct current)."),
        ("periodic", "What is the periodic table?", "The periodic table is a tabular display of the chemical elements, organized by their atomic number, electron configuration, and recurring chemical properties. It was first created by Dmitri Mendeleev."),
        ("memory", "How does memory work?", "Memory works in three main stages: encoding (receiving and processing information), storage (creating a permanent record of the information), and retrieval (recalling the stored information when needed)."),
        ("gravity", "What is gravity?", "Gravity is a fundamental force of attraction that acts between all objects with mass. According to general relativity, gravity is the result of massive objects warping the fabric of spacetime around them."),
        ("telescopes", "How do telescopes work?", "Telescopes work by using lenses or mirrors to gather and focus light from distant objects, making them appear larger, brighter, and closer. Refracting telescopes use lenses, while reflecting telescopes use mirrors."),
        ("ozone", "What is the ozone layer?", "The ozone layer is a region of Earth's stratosphere that absorbs most of the Sun's harmful ultraviolet (UV) radiation. It contains a high concentration of ozone (O3) gas molecules."),
        ("digestion", "How does digestion work?", "Digestion works by breaking down food mechanically (through chewing and churning) and chemically (using enzymes and stomach acid) into small molecules that can be absorbed into the bloodstream for energy and growth."),
        ("supernova", "What is a supernova?", "A supernova is a powerful and luminous stellar explosion that occurs during the last evolutionary stages of a massive star, or when a white dwarf is triggered into runaway nuclear fusion."),
        ("batteries", "How do batteries work?", "Batteries work by converting stored chemical energy into electrical energy through an electrochemical reaction. This reaction moves electrons from one electrode (the anode) to another (the cathode) through an external circuit."),
        ("photovoltaic", "What is photovoltaic energy?", "Photovoltaic energy is the conversion of light into electricity using semiconducting materials that exhibit the photovoltaic effect. It is the primary technology behind solar panels."),
        ("wifi", "How does WiFi work?", "WiFi works by using radio waves to transmit data over a wireless network. A wireless router receives data from the internet, converts it into a radio signal, and broadcasts it to devices with WiFi cards."),
        ("stemcell", "What is stem cell research?", "Stem cell research involves studying stem cells, which have the unique ability to develop into many different cell types in the body, offering potential treatments for diseases, injuries, and tissue regeneration."),
    ]

    documents = []
    for idx, (doc_id, title, text) in enumerate(data[:limit]):
        doc = {
            "doc_id": doc_id,
            "text": text,
            "title": title,
            "source": f"{DATASET_NAME}/fallback",
            "index": idx,
        }
        documents.append(doc)

    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    with open(PROCESSED_FILE, "w", encoding="utf-8") as f:
        for doc in documents:
            f.write(json.dumps(doc, ensure_ascii=False) + "\n")

    logger.info(f"Generated {len(documents)} fallback documents and saved to {PROCESSED_FILE}")
    return documents

