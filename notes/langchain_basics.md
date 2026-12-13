# LangChain basics

A Runnable is a LangChain component that accepts input and produces output. The invoke method runs one input. The batch method runs multiple inputs. A RunnableSequence made with the pipe operator passes one step's output into the next step.

A prompt template fills placeholders such as {topic} before messages are sent to a model. Calling format_messages prepares messages but does not call the AI model. Calling model.invoke sends input to the selected model and receives a response.

Retrieval-augmented generation, or RAG, retrieves relevant passages from documents and gives those passages to a model along with a question. It does not train a new model.
