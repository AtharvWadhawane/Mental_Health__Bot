document.addEventListener("DOMContentLoaded", () => {
  // DOM Elements - Landing Page
  const landingPage = document.getElementById("landing")
  const startChatButton = document.getElementById("startChat")
  const startImageDetectionButton = document.getElementById("startImageDetection")

  // DOM Elements - Chat Interface
  const chatContainer = document.getElementById("chatContainer")
  const chatMessages = document.getElementById("chatMessages")
  const messageInput = document.getElementById("messageInput")
  const sendButton = document.getElementById("sendButton")

  // DOM Elements - Image Detection Interface
  const imageDetectionContainer = document.getElementById("imageDetectionContainer")
  const dropArea = document.getElementById("dropArea")
  const mriInput = document.getElementById("mriInput")
  const uploadSection = document.getElementById("uploadSection")
  const resultSection = document.getElementById("resultSection")
  const uploadedImage = document.getElementById("uploadedImage")
  const diagnosisTitle = document.getElementById("diagnosisTitle")
  const diagnosisResult = document.getElementById("diagnosisResult")
  const diagnosisDescription = document.getElementById("diagnosisDescription")
  const diagnosisRecommendation = document.getElementById("diagnosisRecommendation")
  const analyzeAnotherButton = document.getElementById("analyzeAnother")

  // DOM Elements - Toggle Buttons
  const chatToggle = document.getElementById("chatToggle")
  const imageToggle = document.getElementById("imageToggle")
  const chatToggle2 = document.getElementById("chatToggle2")
  const imageToggle2 = document.getElementById("imageToggle2")

  // Event Listeners - Landing Page
  startChatButton.addEventListener("click", () => {
    landingPage.style.display = "none"
    chatContainer.style.display = "flex"
    // Add initial bot message
    addBotMessage("I am your healthcare Assistant, how can I help you today?")
  })

  startImageDetectionButton.addEventListener("click", () => {
    landingPage.style.display = "none"
    imageDetectionContainer.style.display = "flex"
  })

  // Event Listeners - Chat Interface
  sendButton.addEventListener("click", sendMessage)
  messageInput.addEventListener("keydown", handleKeyDown)

  // Event Listeners - Image Detection Interface
  dropArea.addEventListener("click", () => mriInput.click())
  mriInput.addEventListener("change", handleFileSelect)
  analyzeAnotherButton.addEventListener("click", resetImageDetection)

  // Drag and drop functionality
  ;["dragenter", "dragover", "dragleave", "drop"].forEach((eventName) => {
    dropArea.addEventListener(eventName, preventDefaults, false)
  })
  ;["dragenter", "dragover"].forEach((eventName) => {
    dropArea.addEventListener(eventName, highlight, false)
  })
  ;["dragleave", "drop"].forEach((eventName) => {
    dropArea.addEventListener(eventName, unhighlight, false)
  })

  dropArea.addEventListener("drop", handleDrop, false)

  // Event Listeners - Toggle Buttons
  chatToggle.addEventListener("click", showChatInterface)
  imageToggle.addEventListener("click", showImageInterface)
  chatToggle2.addEventListener("click", showChatInterface)
  imageToggle2.addEventListener("click", showImageInterface)

  // Functions - Chat Interface
  function handleKeyDown(e) {
    if (e.key === "Enter") {
      sendMessage()
    }
  }

  function sendMessage() {
    const message = messageInput.value.trim()

    if (!message) return

    // Add user message to chat
    addUserMessage(message)

    // Clear input
    messageInput.value = ""

    // Show loading indicator
    const loadingId = addLoadingIndicator()

    // Send to backend
    fetchBotResponse(message)
      .then((response) => {
        // Remove loading indicator
        removeLoadingIndicator(loadingId)

        // Add bot response
        addBotMessage(response)
      })
      .catch((error) => {
        console.error("Error:", error)
        removeLoadingIndicator(loadingId)
        addBotMessage("I apologize, but I'm having trouble connecting right now. Please try again later.")
      })
  }

  function addUserMessage(text) {
    const messageDiv = document.createElement("div")
    messageDiv.className = "message-container user-message"

    messageDiv.innerHTML = `
            <div class="avatar">
                <img src="${getStaticUrl("images/user-avatar.png.webp")}" alt="User">
            </div>
            <div class="message-content">
                <div class="message-text">${text}</div>
            </div>
        `

    chatMessages.appendChild(messageDiv)
    scrollToBottom()
  }

  function addBotMessage(text) {
    const messageDiv = document.createElement("div")
    messageDiv.className = "message-container bot-message"

    messageDiv.innerHTML = `
            <div class="avatar">
                <img src="${getStaticUrl("images/bot-avatar.png.jpg")}" alt="Bot">
            </div>
            <div class="message-content">
                <div class="message-text">${text}</div>
            </div>
        `

    chatMessages.appendChild(messageDiv)
    scrollToBottom()
  }

  function addLoadingIndicator() {
    const id = Date.now().toString()
    const loadingDiv = document.createElement("div")
    loadingDiv.className = "message-container bot-message"
    loadingDiv.id = `loading-${id}`

    loadingDiv.innerHTML = `
            <div class="avatar">
                <img src="${getStaticUrl("images/bot-avatar.png.jpg")}" alt="Bot">
            </div>
            <div class="message-content">
                <div class="message-text loading">
                    Thinking
                    <div class="loading-dots">
                        <div class="loading-dot"></div>
                        <div class="loading-dot"></div>
                        <div class="loading-dot"></div>
                    </div>
                </div>
            </div>
        `

    chatMessages.appendChild(loadingDiv)
    scrollToBottom()
    return id
  }

  function removeLoadingIndicator(id) {
    const loadingElement = document.getElementById(`loading-${id}`)
    if (loadingElement) {
      loadingElement.remove()
    }
  }

  function scrollToBottom() {
    chatMessages.scrollTop = chatMessages.scrollHeight
  }

  async function fetchBotResponse(message) {
    const response = await fetch("/chat", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({ message }),
    })

    if (!response.ok) {
      throw new Error("Network response was not ok")
    }

    const data = await response.json()
    return data.response
  }

  // Functions - Image Detection Interface
  function preventDefaults(e) {
    e.preventDefault()
    e.stopPropagation()
  }

  function highlight() {
    dropArea.classList.add("drag-over")
  }

  function unhighlight() {
    dropArea.classList.remove("drag-over")
  }

  function handleDrop(e) {
    const dt = e.dataTransfer
    const files = dt.files

    if (files.length) {
      handleFiles(files)
    }
  }

  function handleFileSelect(e) {
    const files = e.target.files
    if (files.length) {
      handleFiles(files)
    }
  }

  function handleFiles(files) {
    const file = files[0]
    if (file.type.startsWith("image/")) {
      const reader = new FileReader()

      reader.onload = (e) => {
        uploadedImage.src = e.target.result
        uploadSection.style.display = "none"
        resultSection.style.display = "block"

        // Show loading state
        diagnosisResult.textContent = "Analyzing..."
        diagnosisDescription.textContent = "Please wait while we analyze the MRI scan..."
        diagnosisRecommendation.textContent = "Results will appear shortly..."

        // Send to backend for prediction
        predictMRIScan(e.target.result)
      }

      reader.readAsDataURL(file)
    } else {
      alert("Please upload an image file")
    }
  }

  async function predictMRIScan(imageData) {
    try {
      const response = await fetch("/image-predict", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ image: imageData }),
      })

      if (!response.ok) {
        throw new Error("Network response was not ok")
      }

      const data = await response.json()
      updateDiagnosisResults(data)
    } catch (error) {
      console.error("Error:", error)
      diagnosisResult.textContent = "Error analyzing image"
      diagnosisDescription.textContent = "There was a problem processing your MRI scan."
      diagnosisRecommendation.textContent = "Please try again or contact support."
    }
  }

  function updateDiagnosisResults(data) {
    // Update diagnosis title
    diagnosisTitle.textContent = `Diagnosis Results: ${data.class}`

    // Update diagnosis details
    diagnosisResult.textContent = data.class
    diagnosisDescription.textContent = data.description
    diagnosisRecommendation.textContent = data.recommendation
  }

  function resetImageDetection() {
    uploadSection.style.display = "flex"
    resultSection.style.display = "none"
    mriInput.value = ""
  }

  // Functions - Toggle Interface
  function showChatInterface() {
    chatContainer.style.display = "flex"
    imageDetectionContainer.style.display = "none"

    // Update toggle buttons
    chatToggle.classList.add("active")
    imageToggle.classList.remove("active")
    chatToggle2.classList.add("active")
    imageToggle2.classList.remove("active")
  }

  function showImageInterface() {
    chatContainer.style.display = "none"
    imageDetectionContainer.style.display = "flex"

    // Update toggle buttons
    chatToggle.classList.remove("active")
    imageToggle.classList.add("active")
    chatToggle2.classList.remove("active")
    imageToggle2.classList.add("active")
  }

  // Helper function to get static URLs
  function getStaticUrl(path) {
    return `/static/${path}`
  }
})

