clear

switchImage = file.loadImage("images/SWITCH_on_off.png")
switchOnImage = switchImage.getImage(0,128,128,128)
switchOffImage = switchImage.getImage(0,0,128,128)
ledImage = file.loadImage("images/led_red.png")
ledOffImage = ledImage.getImage(0,23,23,23)
ledOnImage = ledImage.getImage(0,0,23,23)


toggleOnSound = file.loadSound("sfx/switchOn.wav")
toggleOffSound = file.loadSound("sfx/switchOff.wav")

Toggle = {}
Toggle.state = false
Toggle.switchSprite = null
Toggle.ledSprite = null
Toggle.x = 0
Toggle.y = 0

Toggle.init = function(x, y, state = false)
    self.x = x
    self.y = y
    self.state = state
    self.switchSprite = new Sprite
    self.ledSprite = new Sprite
    self.switchSprite.scale = [0.5, 0.5]
    if  self.state then
        self.switchSprite.image = switchOnImage
        self.ledSprite.image = ledOnImage
    else
        self.switchSprite.image = switchOffImage
        self.ledSprite.image = ledOffImage
    end if
    self.switchSprite.x = self.x
    self.switchSprite.y = self.y
    self.ledSprite.x = self.x + 14
    self.ledSprite.y = self.y + 20
    self.switchSprite.localBounds = new Bounds
    self.switchSprite.localBounds.width = self.switchSprite.image.width
    self.switchSprite.localBounds.height = self.switchSprite.image.height
    display(4).sprites.push self.ledSprite
    display(4).sprites.push self.switchSprite
end function

Toggle.containsMouse = function
    return self.switchSprite.contains(mouse)
end function

Toggle.toggleState = function
    self.state = not self.state
    if self.state then
        self.switchSprite.image = switchOnImage
        self.ledSprite.image = ledOnImage
    else
        self.switchSprite.image = switchOffImage
        self.ledSprite.image = ledOffImage
    end if
end function

toggles = []
for i in range(0,15)
    noob = new Toggle
    x = (i % 4) * 64 + 64 
    y = floor(i/4) * 64 + 64
    noob.init x, y
    toggles.push noob
end for

wasDown = false
while true
    mouseDown = mouse.button
    if mouseDown and not wasDown then
        for toggle in toggles
            if toggle.containsMouse then toggle.toggleState
        end for
    end if
    wasDown = mouseDown
    yield
end while

clear