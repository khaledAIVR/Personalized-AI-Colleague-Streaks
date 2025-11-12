var smileyMenu = document.getElementById("smiley-menu");
var gifMenu = document.getElementById("giphy-menu");

function toggleAndCloseUserList() {
    var userList = document.getElementById('user-list');
    userList.style.display = userList.style.display === 'block' ? 'none' : 'block';
}

function filterUserList() {
    var searchTerm = document.getElementById('user-search').value.toLowerCase();
    var userListItems = document.querySelectorAll('#user-list ul li');
    userListItems.forEach(function (userListItem) {
        var user = userListItem.textContent.toLowerCase();
        var displayStyle = user.includes(searchTerm) ? 'block' : 'none';
        userListItem.style.display = displayStyle;
    });
}

function toggleSmileyMenu() {
    smileyMenu.style.display = (smileyMenu.style.display === "block") ? "none" : "block";
    // Close the gif menu when opening the smiley menu
    gifMenu.style.display = "none";
}

function addSmiley(smiley) {
    var messageInput = document.getElementById("message");
    messageInput.value += smiley;
    toggleSmileyMenu(); 
}

function toggleGifMenu() {
    gifMenu.style.display = (gifMenu.style.display === "block") ? "none" : "block";
    smileyMenu.style.display = "none";
}
function searchGifs() {
    var searchInput = document.getElementById("giphy-search");
    var searchTerm = searchInput.value;
    // Make a request to fetch GIFs
    fetch(`/get_gifs/${searchTerm}`)
        .then(response => response.json())
        .then(data => {
            console.log("Received data:", data);
            // the data
            displayGifs(data.gifs);
        })
        .catch(error => console.error("Error fetching GIFs", error));
}

function displayGifs(gifUrls) {
    var resultsDiv = document.getElementById("giphy-results");
    resultsDiv.innerHTML = "";
    gifUrls.forEach(url => {
        var img = document.createElement("img");
        var messageInput = document.getElementById("message");
        img.src = url;
        img.alt = "GIF";
        img.style.width = "50%";
        img.style.height = "50%";
        img.style.marginBottom = "5px";
        resultsDiv.appendChild(img);
        img.addEventListener('click', function() {
            // Add the GIF link to the message
            messageInput.value += `<img src="${img.src}" alt="GIF">`;
            sendMessage();
        });
    });
}

function openImageAttach() {
    var imageInput = document.getElementById("image-input");
    imageInput.click();
}

function handleImageInput(input) {
    const selectedImage = input.files[0];
    if (selectedImage) {
        const formData = new FormData();
        formData.append('image', selectedImage);
        //upload to IMGBB
        fetch('/upload_image', { method: 'POST', body: formData })
            .then(response => response.json())
            .then(({ image }) => {
                const messageInput = document.getElementById("message");
                messageInput.value += `<img src="${image}" alt="Uploaded Image">`;
                // Autosend
                sendMessage();
            })
            .catch(error => console.error("Error uploading image", error));
    }
}

document.addEventListener('click', function(event) {
    var target = event.target;
    // Check if the clicked element is outside smiley and GIF menus
    if (!target.closest('#smiley-menu') && !target.closest('#btn-smiley') &&
        !target.closest('#giphy-menu') && !target.closest('#btn-giphy')) {
        smileyMenu.style.display = "none";
        gifMenu.style.display = "none";
    }
});

////////////////////websocket/////////////////////
const socket = io();  // connect to the server

socket.on('connect', function() {
    console.log('Client connected.');
    var room_div = document.getElementById('chat');
    var room_id = room_div.getAttribute('room-id');
    console.log('Client emitting join_room:', room_id);
    socket.emit('join_room', { room_id: room_id });
});

function sendMessage() {
    var room_div = document.getElementById('chat');
    var room_id = room_div.getAttribute('room-id');

    var message = document.getElementById("message");
    var message_text = message.value;
    if(message_text != ''){ //do not send if message is empty
        console.log(room_id)
        socket.emit("new_message", { 'room_id': room_id, message: message_text });
        message.value = ''; // clear the input field
    }
}

socket.on('message', function(data) {  
    var msg = data.msg;
    var nasa_msg = DOMPurify.sanitize(msg);
    var user = data.user;
    var id = data.id
    var time_sent = data.time_sent;
    var img = data.img;
    var message_id = data.message_id || null;
    var usr = user + "{{ }}";
    var li = document.createElement("li");
    li.classList.add(user.toLowerCase());
    li.classList.add('other-user');  // Add a class for styling initial messages differently
    if (message_id) {
        li.setAttribute('data-message-id', message_id);
    }
    var text = document.createTextNode(usr);
    li.appendChild(text);
    li.innerHTML = `<div class="user-profile">
                    <a href="/view_profile/${id}""><img src="${img}" alt="Profile Image" style="width: 30px; height: 30px; border-radius: 50%; margin-right: 10px;"></a>
                    </div>
                    <div class="message-content">
                        <span id="username" style="font-size: small; font-weight: bold;"><a style="text-decoration:none; color:white;" href="/view_profile/${id}">${user}</a> </span>
                        <span style="font-size: small; word-break: break-all;" class="message-text">${nasa_msg}</span>
                        <div class="achievement-badges" data-message-id="${message_id || ''}"></div>
                    </div>
                    <span class="timestamp">${time_sent}</span>`;

    var chatContainer = document.getElementById("chat");
    var isUserNearBottom = chatContainer.scrollHeight - chatContainer.clientHeight <= chatContainer.scrollTop + 1;
    document.getElementById("chat-messages").appendChild(li);
    
    // Load achievements for the new message if message_id exists
    if (message_id) {
        setTimeout(function() {
            loadAchievementsForMessage(message_id);
            attachImageClickHandlers();
        }, 100);
    }
    
    if (isUserNearBottom) {
        chatContainer.scrollTop = chatContainer.scrollHeight;
    }
});

socket.on('disconnect', function() {
    var room_div = document.getElementById('chat');
    var room_id = room_div.getAttribute('room-id');
    socket.emit('leave_room', {room_id: room_id});
});

//Keycheck enter+shift
function keyCheck(event) {
    if(event.key === "Enter") {
        if(event.shiftKey) {  // check if Shift key is pressed
            // prevent default behavior
            event.preventDefault();
            // start a new line
            event.target.value = event.target.value + "\n";
        }
        else {
            event.preventDefault(); 
            sendMessage();
        }
    }
}

////////////////////Achievement Features/////////////////////
var currentMessageId = null;

// Attach click handlers to images in messages
function attachImageClickHandlers() {
    var messageImages = document.querySelectorAll('.message-content img');
    messageImages.forEach(function(img) {
        if (!img.hasAttribute('data-achievement-handler')) {
            img.setAttribute('data-achievement-handler', 'true');
            img.style.cursor = 'pointer';
            img.addEventListener('click', function(e) {
                e.stopPropagation();
                var messageContent = img.closest('.message-content');
                if (messageContent) {
                    var messageItem = messageContent.closest('li[data-message-id]');
                    if (messageItem) {
                        var messageId = messageItem.getAttribute('data-message-id');
                        console.log('Image clicked, message_id:', messageId);
                        if (messageId) {
                            showDiamondModal(messageId);
                        } else {
                            console.error('No message_id found for clicked image');
                        }
                    } else {
                        console.error('No message item found for clicked image');
                    }
                } else {
                    console.error('No message-content found for clicked image');
                }
            });
        }
    });
}

// Show diamond selection modal
function showDiamondModal(messageId) {
    currentMessageId = messageId;
    console.log('Setting currentMessageId to:', messageId);
    var modal = document.getElementById('diamond-modal');
    if (modal) {
        modal.style.display = 'block';
    } else {
        console.error('Diamond modal not found');
    }
}

// Close modal
function closeDiamondModal() {
    var modal = document.getElementById('diamond-modal');
    if (modal) {
        modal.style.display = 'none';
    }
    currentMessageId = null;
}

// Handle diamond selection
function selectDiamond(type) {
    if (!currentMessageId) {
        console.error('No currentMessageId set');
        return;
    }
    
    console.log('Marking achievement for message:', currentMessageId, 'type:', type);
    
    // Mark achievement (no daily limit check)
    fetch('/mark_achievement', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({
            message_id: currentMessageId,
            achievement_type: type
        })
    })
    .then(response => response.json())
    .then(data => {
        console.log('Achievement response:', data);
        if (data.success) {
            // Reload achievements for this specific message
            setTimeout(function() {
                loadAchievementsForMessage(currentMessageId);
            }, 100);
            closeDiamondModal();
        } else {
            alert('Error: ' + (data.error || 'Failed to mark achievement'));
        }
    })
    .catch(error => {
        console.error('Error:', error);
        alert('Failed to mark achievement');
    });
}

// Load achievements for a message
function loadAchievementsForMessage(messageId) {
    if (!messageId) return;
    
    fetch(`/get_achievements/${messageId}`)
        .then(response => response.json())
        .then(data => {
            if (data.achievements) {
                displayAchievements(messageId, data.achievements);
            }
        })
        .catch(error => {
            console.error('Error loading achievements:', error);
        });
}

// Display achievements on images
function displayAchievements(messageId, achievements) {
    var badgeContainer = document.querySelector(`.achievement-badges[data-message-id="${messageId}"]`);
    if (!badgeContainer) return;
    
    // Find images in the message
    var messageItem = badgeContainer.closest('li[data-message-id]');
    if (!messageItem) return;
    
    var images = messageItem.querySelectorAll('.message-content img');
    if (images.length === 0) return;
    
    // Remove all existing badges first
    images.forEach(function(img) {
        var wrapper = img.parentElement;
        if (wrapper && wrapper.classList.contains('image-wrapper')) {
            var existingBadge = wrapper.querySelector('.achievement-badge');
            if (existingBadge) {
                existingBadge.remove();
            }
        }
    });
    
    if (achievements.length === 0) return;
    
    // Group achievements by type - prioritize double diamonds
    var hasDouble = false;
    var hasSingle = false;
    achievements.forEach(function(achievement) {
        if (achievement.achievement_type === 'double') {
            hasDouble = true;
        } else if (achievement.achievement_type === 'single') {
            hasSingle = true;
        }
    });
    
    // Display badges on each image
    images.forEach(function(img) {
        // Check if image is already wrapped
        var wrapper = img.parentElement;
        if (!wrapper || !wrapper.classList.contains('image-wrapper')) {
            // Create wrapper if it doesn't exist
            wrapper = document.createElement('div');
            wrapper.className = 'image-wrapper';
            wrapper.style.position = 'relative';
            wrapper.style.display = 'inline-block';
            img.parentNode.insertBefore(wrapper, img);
            wrapper.appendChild(img);
        }
        
        // Create badge
        var badge = document.createElement('div');
        badge.className = 'achievement-badge';
        var badgeText = '';
        if (hasDouble) {
            badgeText = '💎💎';
            badge.style.width = '34px';
            badge.style.fontSize = '10px';
            badge.style.letterSpacing = '-1px';
        } else if (hasSingle) {
            badgeText = '💎';
            badge.style.width = '30px';
            badge.style.fontSize = '12px';
        }
        badge.textContent = badgeText;
        badge.title = `${achievements.length} achievement(s)`;
        wrapper.appendChild(badge);
    });
}

// Socket listener for achievement updates
socket.on('achievement_update', function(data) {
    if (data.message_id) {
        loadAchievementsForMessage(data.message_id);
    }
});

// Initialize on page load
document.addEventListener('DOMContentLoaded', function() {
    // Attach image click handlers
    attachImageClickHandlers();
    
    // Modal close handlers
    var modal = document.getElementById('diamond-modal');
    if (modal) {
        var closeBtn = modal.querySelector('.close-modal');
        if (closeBtn) {
            closeBtn.addEventListener('click', closeDiamondModal);
        }
        
        // Close on outside click
        window.addEventListener('click', function(event) {
            if (event.target === modal) {
                closeDiamondModal();
            }
        });
        
        // Diamond button handlers
        var diamondBtns = modal.querySelectorAll('.diamond-btn');
        diamondBtns.forEach(function(btn) {
            btn.addEventListener('click', function() {
                var type = btn.getAttribute('data-type');
                selectDiamond(type);
            });
        });
    }
    
    // Re-attach handlers when new messages arrive
    var observer = new MutationObserver(function(mutations) {
        attachImageClickHandlers();
    });
    
    var chatMessages = document.getElementById('chat-messages');
    if (chatMessages) {
        observer.observe(chatMessages, { childList: true, subtree: true });
    }
});