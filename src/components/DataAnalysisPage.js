import Head from 'next/head';

const charts = [
    {
        title: 'What Gets Mentioned Most',
        subtitle: 'Shows the words that appear most often, helping teams spot recurring priorities and concerns.',
        src: '/analysis/top_words.png'
    },
    {
        title: 'What Makes Each Dataset Different',
        subtitle: 'Highlights language that is unusually common in one group of documents compared with another.',
        src: '/analysis/distinctive_words.png'
    },
    {
        title: 'Common Two-Word Phrases',
        subtitle: 'Finds repeated phrases that can reveal shared concerns, service themes, or customer pain points.',
        src: '/analysis/top_bigrams.png'
    },
    {
        title: 'Common Three-Word Phrases',
        subtitle: 'Gives a more detailed view of repeated language and how people frame issues.',
        src: '/analysis/top_trigrams.png'
    },
    {
        title: 'How Closely Texts Overlap',
        subtitle: 'Shows whether two sets of documents are saying similar things or speaking in different ways.',
        src: '/analysis/sentence_similarity_distribution.png'
    },
    {
        title: 'Document Pattern Map',
        subtitle: 'Groups similar sentences visually so teams can see clusters, outliers, and areas of overlap.',
        src: '/analysis/sentence_embedding_projection.png'
    },
    {
        title: 'Main Themes by Size',
        subtitle: 'Shows which themes dominate a text collection and which are more specialist or emerging.',
        src: '/analysis/bertopic_topic_sizes.png'
    },
    {
        title: 'Words Behind Each Theme',
        subtitle: 'Makes each theme easier to interpret by showing the terms most strongly associated with it.',
        src: '/analysis/bertopic_top_terms.png'
    }
];

export default function DataAnalysisPage() {
    return (
        <div className="decol-page analysis-page">
            <Head>
                <title>Text Data Analysis | SBS Decolonisation Project</title>
                <meta
                    name="description"
                    content="A plain-language data analysis page showing how text datasets can be measured, compared and turned into useful evidence."
                />
            </Head>

            <header className="decol-hero analysis-hero">
                <div className="decol-container">
                    <p className="decol-kicker">Text Data Analysis</p>
                    <h1>Turning Text Into Evidence</h1>
                    <p>
                        A practical way to measure what people, documents, interviews, feedback forms, reports, or
                        case notes are really saying at scale.
                    </p>
                    <div className="analysis-hero-actions">
                        <a className="decol-btn decol-btn-light" href="/">
                            Back to project
                        </a>
                        <a className="decol-btn decol-btn-light" href="/cv">
                            View CV
                        </a>
                        <a className="decol-btn decol-btn-light" href="https://github.com/UnbrokenCocoon/Samuel-Smiles-DA">
                            Use the code
                        </a>
                    </div>
                </div>
            </header>

            <main className="decol-container decol-main">
                <section className="analysis-summary">
                    <article className="decol-card">
                        <h2>What This Does</h2>
                        <p>
                            This approach turns large sets of text into clear evidence. It shows what appears most
                            often, what changes between groups, which themes dominate, and where different documents
                            tell the same story in different words.
                        </p>
                    </article>
                    <article className="decol-card">
                        <h2>Why Employers Care</h2>
                        <p>
                            The same method can support KPIs around engagement, service quality, inclusion, risk,
                            complaints, policy impact, customer feedback, staff surveys, research outputs and reporting.
                            It helps move from selected quotes to measurable patterns.
                        </p>
                    </article>
                    <article className="decol-card">
                        <h2>Reusable Method</h2>
                        <p>
                            The example charts below use two public texts, but the same code can be adapted for survey
                            comments, interview transcripts, consultation responses, case records, job adverts, reports
                            or any other text dataset.
                        </p>
                    </article>
                </section>

                <section>
                    <h2>Example Outputs</h2>
                    <p>
                        These charts are a demonstration of how text can be made measurable. In an employer setting,
                        the labels and interpretation would be tailored to the organisation's goals and reporting needs.
                    </p>
                    <div className="analysis-chart-grid">
                        {charts.map((chart) => (
                            <article className="analysis-chart-card" key={chart.src}>
                                <div>
                                    <h3>{chart.title}</h3>
                                    <p>{chart.subtitle}</p>
                                </div>
                                <img src={chart.src} alt={`${chart.title} chart`} />
                            </article>
                        ))}
                    </div>
                </section>
            </main>
        </div>
    );
}
