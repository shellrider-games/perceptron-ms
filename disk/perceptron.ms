import "mathUtil"

clear
gfx.drawImage file.loadImage("images/background.png"), 0, 0

switchImage = file.loadImage("images/SWITCH_on_off.png")
switchOnImage = switchImage.getImage(0,128,128,128)
switchOffImage = switchImage.getImage(0,0,128,128)
ledImage = file.loadImage("images/led_red.png")
ledOffImage = ledImage.getImage(0,23,23,23)
ledOnImage = ledImage.getImage(0,0,23,23)

knobBaseImage = file.loadImage("images/base.png")
knobImage = file.loadImage("images/knob.png")
knobIndicatorImage = file.loadImage("images/indicator.png")

meterBaseImage = file.loadImage("images/meter_1_case_face.png")
meterNeedleImage = file.loadImage("images/meter_2_needle.png")
meterCoverImage = file.loadImage("images/meter_3_front_cover.png")
meterGlassImage = file.loadImage("images/meter_4_glass.png")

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

Knob = {}
Knob.x = 0
Knob.y = 0
Knob.value = 0
Knob.rotation = 0
Knob.clicked = false
Knob.lastMousePosition = {"x" : -1, "y":-1}
Knob.lastValue = 0

Knob.init = function(x,y, rotation)
    self.x = x
    self.y = y
    self.rotation = rotation
    self.bounds = new Bounds
    self.bounds.x = x
    self.bounds.y = y
    self.bounds.width = 43
    self.bounds.height = 43
    self.baseSprite = new Sprite
    self.baseSprite.image = knobBaseImage
    self.baseSprite.x = x
    self.baseSprite.y = y
    self.knobSprite = new Sprite
    self.knobSprite.image = knobImage
    self.knobSprite.x = x
    self.knobSprite.y = y
    self.indicatorSprite = new Sprite
    self.indicatorSprite.image = knobIndicatorImage
    self.indicatorSprite.x = x
    self.indicatorSprite.y = y
    self.baseSprite.scale = [0.5,0.5]
    self.knobSprite.scale = [0.5,0.5]
    self.indicatorSprite.scale = [0.5,0.5]
    display(4).sprites.push self.baseSprite
    display(4).sprites.push self.knobSprite
    display(4).sprites.push self.indicatorSprite
end function

Knob.rotate = function(value)
    self.value = mathUtil.clamp(value, -10, 10)
    self.rotation = self.value * 13
end function

Knob.checkClick = function
    if self.bounds.contains(mouse) then
        self.clicked = true
        self.lastMousePosition.x = mouse.x
        self.lastMousePosition.y = mouse.y
        self.lastValue = self.value
    end if
end function

Knob.checkRotate = function
    if not self.clicked then return
    self.rotate self.lastValue - (mouse.x - self.lastMousePosition.x) * 0.1
    self.indicatorSprite.rotation = self.rotation
end function

toggles = []
for i in range(0,15)
    noob = new Toggle
    x = (i % 4) * 64 + 64 
    y = floor(i/4) * 64 + 64
    noob.init x, y
    toggles.push noob
end for

knobs = []
for i in range(0,15)
    noob = new Knob
    x = (i % 4) * 64 + 360 
    y = floor(i/4) * 64 + 64
    noob.init x, y, 0
    knobs.push noob
end for

calculateOutputValue = function
    value = 0
    for i in range(0,15)
        if toggles[i].state then
            value = value + knobs[i].value
        end if
    end for
    return value
end function

meterBase = new Sprite
meterBase.image = meterBaseImage
meterBase.x = 780
meterBase.y = 140
meterBase.scale = [0.5,0.5]
display(4).sprites.push meterBase

meterNeedle = new Sprite
meterNeedle.image = meterNeedleImage
meterNeedle.x = 780
meterNeedle.y = 104
meterNeedle.scale = [0.5,0.5]
display(4).sprites.push meterNeedle

meterCover = new Sprite
meterCover.image = meterCoverImage
meterCover.x = 780
meterCover.y = 140
meterCover.scale = [0.5,0.5]
display(4).sprites.push meterCover

meterGlass = new Sprite
meterGlass.image = meterGlassImage
meterGlass.x = 780
meterGlass.y = 140
meterGlass.scale = [0.5,0.5]
display(4).sprites.push meterGlass

wasDown = false
while true
    mouseDown = mouse.button
    if mouseDown and not wasDown then
        for toggle in toggles
            if toggle.containsMouse then toggle.toggleState
        end for
        for knob in knobs
            knob.checkClick
        end for
    else if mouseDown and wasDown then
        for knob in knobs
            knob.checkRotate
        end for
    else if not mouseDown and wasDown then
        for knob in knobs
            knob.clicked = false
        end for
    end if
    currentValue = calculateOutputValue
    currentValue = currentValue/160 * 50
    meterNeedle.rotation = currentValue
    wasDown = mouseDown
    yield
end while

clear