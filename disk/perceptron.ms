import "mathUtil"

clear

switchImage = file.loadImage("images/SWITCH_on_off.png")
switchOnImage = switchImage.getImage(0,128,128,128)
switchOffImage = switchImage.getImage(0,0,128,128)
ledImage = file.loadImage("images/led_red.png")
ledOffImage = ledImage.getImage(0,23,23,23)
ledOnImage = ledImage.getImage(0,0,23,23)

knobBaseImage = file.loadImage("images/base.png")
knobDialImage = file.loadImage("images/knob.png")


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

knob = {}
knob.rotation = 0
knob.bounds = new Bounds
knob.bounds.x = 480
knob.bounds.y = 320
knob.bounds.width = 86
knob.bounds.height = 86
knob.baseSprite = new Sprite
knob.baseSprite.image = knobBaseImage
knob.baseSprite.x = 480
knob.baseSprite.y = 320
knob.knobSprite = new Sprite
knob.knobSprite.image = knobDialImage
knob.knobSprite.x = 480
knob.knobSprite.y = 320
display(4).sprites.push knob.baseSprite
display(4).sprites.push knob.knobSprite
knob.rotate = function(value)
    knob.rotation = mathUtil.clamp(value, -130, 130)
end function

wasDown = false
knobClicked = false
lastMousePosition = {"x":-1,"y":-1}
lastRotation = 0
while true
    mouseDown = mouse.button
    if mouseDown and not wasDown then
        for toggle in toggles
            if toggle.containsMouse then toggle.toggleState
        end for
        if knob.bounds.contains(mouse) then
            knobClicked = true
            lastMousePosition.x = mouse.x
            lastMousePosition.y = mouse.y
            lastRotation = knob.rotation
        end if
    else if mouseDown and wasDown and knobClicked then
        knob.rotate lastRotation - (mouse.x - lastMousePosition.x)
        knob.knobSprite.rotation = knob.rotation
    else if not mouseDown and wasDown then
        knobClicked = false
    end if
    wasDown = mouseDown
    yield
end while

clear