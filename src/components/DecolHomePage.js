import Head from 'next/head';
import Script from 'next/script';

export default function DecolHomePage() {
    return (
        <div className="decol-page">
            <Head>
                <title>SBS Decolonisation Project | University of York</title>
                <meta
                    name="description"
                    content="SBS Decolonisation Project at the University of York School for Business and Society."
                />
            </Head>

            <Script
                src="https://www.gstatic.com/dialogflow-console/fast/messenger/bootstrap.js?v=1"
                strategy="afterInteractive"
            />

            <header id="top" className="decol-hero">
                <div className="decol-container">
                    <p className="decol-kicker">School for Business and Society</p>
                    <h1>SBS Decolonisation Project</h1>
                    <p>Funded by the University of York's Learning and Teaching Fund</p>
                    <p>
                        <em>Elucidate. Enable. Embed.</em>
                    </p>
                    <div className="analysis-hero-actions">
                        <a className="decol-btn decol-btn-light" href="/analysis">
                            View analysis
                        </a>
                        <a className="decol-btn decol-btn-light" href="/cv">
                            View CV page
                        </a>
                    </div>
                </div>
            </header>

            <main className="decol-container decol-main">
                <section>
                    <h2>Project Overview</h2>
                    <p>
                        The SBS Decolonisation Project (2023-2024) was a pioneering initiative to embed meaningful,
                        sustainable decolonisation practices into teaching and learning across the School for Business
                        and Society. Grounded in staff surveys, student feedback, expert interviews, and institutional
                        critique, we moved beyond performative gestures to design structural, resourced, and student-led
                        change.
                    </p>
                    <p>
                        This project did not seek to "finish" decolonisation. It recognised it as an ongoing,
                        relational, and often uncomfortable process of transformation. We now offer a framework for
                        lasting impact: <strong>Elucidate, Enable, Embed.</strong>
                    </p>
                </section>

                <section>
                    <h2>Key Findings</h2>
                    <div className="decol-grid">
                        <article className="decol-card">
                            <h3>Decolonisation Is Not Diversification</h3>
                            <p>
                                While many conflated decolonisation with EDI or curriculum diversification, our research
                                confirmed they are distinct. Decolonisation interrogates epistemic hierarchies: who
                                produces knowledge? Whose voices are centred? It challenges power, not just
                                representation.
                            </p>
                        </article>
                        <article className="decol-card">
                            <h3>Labour Is Unequal</h3>
                            <p>
                                Decolonisation work is overwhelmingly carried by Minoritised staff and students, often
                                unpaid, emotionally taxing, and institutionally invisible. True equity requires
                                resourcing, not expectation.
                            </p>
                        </article>
                        <article className="decol-card">
                            <h3>Students Want Structure, Not Forums</h3>
                            <p>
                                Open-ended staff-student collectives failed to attract sustained student participation.
                                Students demanded clear roles, outcomes, and agency, leading to our student-led model
                                and AI chatbot.
                            </p>
                        </article>
                        <article className="decol-card">
                            <h3>Barriers Are Systemic</h3>
                            <p>
                                Workload, lack of access to non-Western texts, fear of overstepping academic autonomy,
                                and institutional apathy were consistent barriers. Change cannot rely on passion alone.
                            </p>
                        </article>
                    </div>
                </section>

                <section>
                    <h2>The Three Es Framework</h2>
                    <p>To navigate complexity, we propose a sustainable strategy built on three pillars:</p>

                    <div className="decol-table-wrap">
                        <table className="decol-table">
                            <thead>
                                <tr>
                                    <th>Pillar</th>
                                    <th>Action</th>
                                </tr>
                            </thead>
                            <tbody>
                                <tr>
                                    <td>
                                        <strong>Elucidate</strong>
                                    </td>
                                    <td>
                                        Draft a co-created <strong>SBS Decolonisation Statement</strong> distinct from,
                                        but aligned with, the University's. Publish a dynamic, annually updated{' '}
                                        <strong>SBS Decolonisation Toolkit</strong> with reading lists, reflection
                                        prompts, and case studies.
                                    </td>
                                </tr>
                                <tr>
                                    <td>
                                        <strong>Enable</strong>
                                    </td>
                                    <td>
                                        Introduce <strong>paid student roles</strong>, such as Decolonisation Research
                                        Trainees, to audit modules. Offer staff{' '}
                                        <strong>workload bidding opportunities</strong> to decolonise specific modules.
                                        Deliver blended workshops grounded in critical reflection.
                                    </td>
                                </tr>
                                <tr>
                                    <td>
                                        <strong>Embed</strong>
                                    </td>
                                    <td>
                                        Integrate decolonisation into <strong>student evaluations</strong>, create{' '}
                                        <strong>dedicated accountability roles</strong> within T&amp;L/EDI committees,
                                        and pilot a cross-school module:{' '}
                                        <em>Equality, Diversity, Inclusion and Decolonisation in Business and Society</em>.
                                    </td>
                                </tr>
                            </tbody>
                        </table>
                    </div>
                </section>

                <section>
                    <h2>Engaging With Criticism</h2>
                    <p>
                        We did not avoid controversy. We engaged with it, because decolonisation demands honesty. Here
                        are key criticisms and our evidence-informed responses:
                    </p>

                    <div className="decol-quote">
                        <strong>Criticism:</strong> "Decolonisation is a politicised left-wing agenda threatening
                        academic freedom."
                        <br />
                        <strong>Response:</strong> Decolonisation is not political activism; it is epistemic
                        accountability. It asks: whose knowledge counts? Why? This is not ideological; it is scholarly.
                    </div>

                    <div className="decol-quote">
                        <strong>Criticism:</strong> "It's just about changing reading lists."
                        <br />
                        <strong>Response:</strong> Curriculum diversification is a starting point, not the goal. True
                        decolonisation interrogates how knowledge is produced, validated, and legitimised, not just who
                        is named on the syllabus.
                    </div>

                    <div className="decol-quote">
                        <strong>Criticism:</strong> "Why should a colonial institution like York lead this?"
                        <br />
                        <strong>Response:</strong> Precisely because we are. We acknowledge our complicity.
                        Decolonisation begins with self-critical humility, not performative virtue.
                    </div>
                </section>

                <section>
                    <h2>Innovation: Meet Decol, Your AI Decolonisation Companion</h2>
                    <p>
                        One of our most significant contributions is not a report; it is a tool. We designed and
                        launched <strong>Decol</strong>: an AI-powered chatbot that answers student questions about
                        decolonisation in real time, privately, and accessibly.
                    </p>

                    <div className="decol-chatbot">
                        <p>
                            <strong>Need help understanding decolonisation?</strong>
                        </p>
                        <p>
                            Ask <em>Decol</em> your questions anytime: no judgment, no pressure.
                        </p>

                        <ul>
                            <li>"What does decolonisation mean in my business module?"</li>
                            <li>"Can I suggest a non-Western author for my reading list?"</li>
                            <li>"Is this just about politics?"</li>
                            <li>"Where can I find sources from the Global South?"</li>
                        </ul>

                        <p>
                            It reduces burden on staff, normalises dialogue, and makes decolonisation tangible, not
                            abstract.
                        </p>

                        <df-messenger
                            intent="WELCOME"
                            chat-title="Decol"
                            agent-id="cb1de7e2-9bcf-4530-8ab2-8c5a72f87968"
                            language-code="en"
                        />
                    </div>
                </section>

                <section>
                    <h2>Legacy &amp; Vision</h2>
                    <p>We learned that decolonisation is not about adding voices; it is about changing the room.</p>
                    <p>
                        From staff-led forums to student-led collectives
                        <br />
                        From workshops to paid roles
                        <br />
                        From abstract debates to concrete tools and accountability
                        <br />
                        From silence to AI-mediated dialogue
                    </p>

                    <div className="decol-highlight">
                        <p>
                            <strong>Decolonisation is not a destination.</strong>
                            <br />
                            It is a way of being in the world.
                            <br />
                            And now, thanks to this project, it is also a chatbot.
                        </p>
                    </div>

                    <p>
                        The SBS Decolonisation Project has laid the foundation for the School to become a national
                        exemplar in ethically grounded, institutionally supported curriculum transformation. We invite
                        you to join us in continuing this journey.
                    </p>

                    <a href="#top" className="decol-btn">
                        Return to Top
                    </a>
                </section>
            </main>

            <footer className="decol-footer">
                <div className="decol-container">
                    <p>
                        SBS Decolonisation Project | University of York | 2023-2024 | Funded by the Learning and Teaching
                        Fund
                    </p>
                    <p>Developed by Kelly Devenney, Jenny Threlfall, Nivedita Kohtiyal, Thomas Compton, Ge Huang</p>
                    <p>&copy; 2025 University of York. All rights reserved.</p>
                </div>
            </footer>
        </div>
    );
}
